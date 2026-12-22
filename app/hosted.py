"""Single-process hosted pilot. Never expose the local Gradio server to the internet."""

import asyncio
import hashlib
import json
import logging
import os
import secrets
import sys
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
from string import Template

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import Route

from .access import Access
from .analysis import EXAMPLES
from .intake import MAX_BYTES, MAX_CHARS, read_thread
from .service import exchange

WEB = Path(__file__).with_name("web")
COOKIE = "__Host-mapper"
TTL = 4 * 3600
MAX_INPUT = {"text": 4 * MAX_CHARS, "pdf": MAX_BYTES, "eml": MAX_BYTES}
SECURITY = {
    "Cache-Control": "private, no-store",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; "
        "base-uri 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


@dataclass
class Session:
    member: str
    expires: float
    preview: bytes | None = None


class Guard(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        origin = os.environ.get("RENDER_EXTERNAL_URL") or "https://" + request.headers["host"]
        if request.method == "POST" and request.headers.get("origin") != origin.rstrip("/"):
            response = JSONResponse({"error": "Open the app and try again."}, 403)
        else:
            response = await call_next(request)
        response.headers.update(SECURITY)
        return response


async def body(request: Request, limit: int) -> bytes:
    data = bytearray()
    try:
        async with asyncio.timeout(30):
            async for chunk in request.stream():
                if len(data) + len(chunk) > limit:
                    raise HTTPException(413, "This request is too large. Try a shorter thread.")
                data.extend(chunk)
    except TimeoutError:
        raise HTTPException(408, "Upload timed out. Please try again.") from None
    return bytes(data)


async def parse_private(kind: str, data: bytes) -> dict:
    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-m",
        "app.preview",
        kind,
        env={"PYTHONUTF8": "1"},
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        async with asyncio.timeout(40):
            result, _ = await process.communicate(data)
        if process.returncode == 0:
            return json.loads(result)
    except (TimeoutError, ValueError):
        pass
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    return {"error": "Preview could not finish. Use a smaller file or paste the thread."}


def fingerprint(thread: dict) -> bytes:
    return hashlib.sha256(json.dumps(thread, sort_keys=True).encode()).digest()


def create_app() -> Starlette:
    for name in ("openai", "httpx", "httpx2", "pypdf"):
        logging.getLogger(name).setLevel(logging.CRITICAL + 1)
    access = Access()
    login_slot = asyncio.Lock()
    sessions: dict[str, Session] = {}
    events: dict[str, deque[float]] = defaultdict(deque)
    preview_slot, analysis_slot = asyncio.Lock(), asyncio.Lock()
    example = exchange({"op": "demo"})
    if not example.get("demo"):
        raise RuntimeError("The bundled example failed validation.")
    layout = Template((WEB / "hosted.html").read_text(encoding="utf-8"))
    login_form = (WEB / "login.html").read_text(encoding="utf-8")
    login_form = login_form.replace("{{password_hidden}}", "" if access.has_password else "hidden")
    login_form = login_form.replace("{{code_open}}", "" if access.has_password else "open")
    bundle = "\n".join(
        (WEB / filename).read_text(encoding="utf-8")
        for filename in ("hosted.js", "plan.js", "draft.js", "flow.js", "view.js")
    )
    assets = {
        "mapper.js": ("(() => {\n" + bundle + "\n})();", "text/javascript"),
        "style.css": (
            b"\n".join((WEB / f).read_bytes() for f in ("style.css", "flow.css")),
            "text/css",
        ),
        "favicon.png": ((WEB / "favicon.png").read_bytes(), "image/png"),
        "apple-touch-icon.png": ((WEB / "apple-touch-icon.png").read_bytes(), "image/png"),
        "icon.svg": ((WEB / "icon.svg").read_bytes(), "image/svg+xml"),
        "main-st.pdf": ((EXAMPLES / "main-st.pdf").read_bytes(), "application/pdf"),
    }

    # Only these fixed, synthetic conversations are available without signing in.
    cases = {}
    for slug in ("harbour", "quay", "cedar"):
        raw = (WEB.parents[1] / "benchmarks" / "v1" / "threads" / f"{slug}.txt").read_bytes()
        cases[slug] = read_thread("text", raw).model_dump()
        email = b"MIME-Version: 1.0\nContent-Type: text/plain; charset=us-ascii\n" + raw
        assets[f"{slug}.eml"] = (email.replace(b"\n", b"\r\n"), "message/rfc822")

    def consume(key: str, maximum: int, period: int) -> None:
        now = time.monotonic()
        queue = events[key]
        while queue and queue[0] <= now - period:
            queue.popleft()
        if len(queue) >= maximum:
            raise HTTPException(429, "Usage limit reached. Try again later.")
        queue.append(now)

    def session(request: Request) -> Session | None:
        now = time.monotonic()
        for key in [key for key, value in sessions.items() if value.expires <= now]:
            del sessions[key]
        return sessions.get(request.cookies.get(COOKIE, ""))

    def require_session(request: Request) -> Session:
        active = session(request)
        if active is None:
            raise HTTPException(401, "Please sign in again to use the private workspace.")
        return active

    def page(mode: str, error: str = "", code: int = 200) -> HTMLResponse:
        ai_ready = bool(os.environ.get("OPENAI_API_KEY", "").strip())
        return HTMLResponse(
            layout.substitute(
                mode=mode,
                badge={
                    "public": "Interactive demo",
                    "workspace": "Private workspace",
                    "login": "Invite only",
                }[mode],
                controls={
                    "public": '<a class="ghost" href="/workspace">Sign in</a>',
                    "workspace": '<form method="post" action="/logout"><button class="ghost">Sign out</button></form>',
                    "login": '<a class="ghost" href="/">View demo</a>',
                }[mode],
                content=login_form.replace("{{error}}", error) if mode == "login" else "",
                script="" if mode == "login" else '<script defer src="/assets/mapper.js"></script>',
                ready="yes" if mode == "workspace" and ai_ready else "no",
            ),
            status_code=code,
        )

    async def home(request: Request) -> Response:
        return page("public")

    async def workspace(request: Request) -> Response:
        return page("workspace" if session(request) else "login")

    async def login(request: Request) -> Response:
        if (
            request.headers.get("content-type", "").split(";")[0]
            != "application/x-www-form-urlencoded"
        ):
            raise HTTPException(415, "Use the sign-in form.")
        try:
            consume("login", 30, 60)
        except HTTPException:
            return page("login", "Too many attempts. Try again in a minute.", 429)
        raw = await body(request, 4096)
        if not raw.startswith(b"code="):
            try:
                consume("password", 6, 60)
            except HTTPException:
                return page("login", "Too many attempts. Try again in a minute.", 429)
        if login_slot.locked():
            return page("login", "Sign-in is busy. Please try again in a moment.", 429)
        async with login_slot:
            member = await run_in_threadpool(access.verify, raw)
        if not member:
            return page("login", "Check your sign-in details and try again.", 401)
        session(request)
        sessions.pop(request.cookies.get(COOKIE, ""), None)
        if len(sessions) >= 128:
            sessions.pop(next(iter(sessions)))
        token = secrets.token_urlsafe(32)
        sessions[token] = Session(member, time.monotonic() + TTL)
        response = RedirectResponse("/workspace", status_code=303)
        response.set_cookie(
            COOKIE, token, max_age=TTL, secure=True, httponly=True, samesite="strict", path="/"
        )
        return response

    async def logout(request: Request) -> Response:
        sessions.pop(request.cookies.get(COOKIE, ""), None)
        response = RedirectResponse("/", status_code=303)
        response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="strict", path="/")
        return response

    async def preview(request: Request) -> Response:
        active = require_session(request)
        kind = request.path_params["kind"]
        if kind != "sample" and kind not in MAX_INPUT:
            raise HTTPException(400, "Choose PDF, EML or pasted text.")
        if preview_slot.locked():
            raise HTTPException(429, "Another preview is running. Please try again shortly.")
        consume("preview:" + active.member, 20, 600)
        async with preview_slot:
            if kind == "sample":
                # Only the bundled PDF is eligible for the hand-mapped brief.
                await body(request, 0)
                result = await parse_private("pdf", assets["main-st.pdf"][0])
            else:
                data = await body(request, MAX_INPUT[kind])
                result = await parse_private(kind, data)
        if "thread" not in result:
            return JSONResponse(result, 400)
        if kind == "sample":
            active.preview = None
            if result["thread"] != example["thread"]:
                raise HTTPException(503, "The sample does not match its map. Try again later.")
            return JSONResponse({**result, "sample": True, "ready": False})
        active.preview = fingerprint(result["thread"])
        result["ready"] = bool(os.environ.get("OPENAI_API_KEY", "").strip())
        return JSONResponse(result)

    async def analyse(request: Request) -> Response:
        active = require_session(request)
        if analysis_slot.locked():
            raise HTTPException(429, "Another analysis is running. Please try again shortly.")
        async with analysis_slot:
            try:
                payload = json.loads(await body(request, 2_500_000))
                if not isinstance(payload, dict) or payload.get("consent") is not True:
                    raise HTTPException(400, "Confirm permission to send the text first.")
                thread = payload.get("thread")
                if not isinstance(thread, dict) or active.preview != fingerprint(thread):
                    raise HTTPException(409, "Please preview this thread again before mapping.")
            except (ValueError, RecursionError):
                raise HTTPException(
                    400, "Invalid request. Please review the thread again."
                ) from None
            if not os.environ.get("OPENAI_API_KEY", "").strip():
                raise HTTPException(503, "AI mapping is disabled. Preview is available.")
            consume("analyse:" + active.member, 5, 3600)
            consume("total", 20, 3600)
            result = await run_in_threadpool(
                exchange, {"op": "analyse", "consent": True, "thread": thread}
            )
            return JSONResponse(result, 400 if "error" in result else 200)

    async def demo(request: Request) -> Response:
        return JSONResponse(example)

    async def case(request: Request) -> Response:
        slug = request.path_params["slug"]
        if slug not in cases:
            raise HTTPException(404, "Example not found.")
        return JSONResponse({"thread": cases[slug], "fictional": True})

    async def health(request: Request) -> Response:
        return JSONResponse({"status": "ok"})

    async def asset(request: Request) -> Response:
        name = request.path_params.get("filename", request.url.path.lstrip("/"))
        if name == "favicon.ico":
            name = "favicon.png"
        if name not in assets:
            raise HTTPException(404)
        content, kind = assets[name]
        return Response(content, media_type=kind)

    async def error(request: Request, exc: HTTPException) -> Response:
        return JSONResponse({"error": exc.detail}, status_code=exc.status_code)

    return Starlette(
        routes=[
            Route("/", home),
            Route("/workspace", workspace),
            Route("/login", login, methods=["POST"]),
            Route("/logout", logout, methods=["POST"]),
            Route("/favicon.ico", asset),
            Route("/favicon.png", asset),
            Route("/apple-touch-icon.png", asset),
            Route("/assets/{filename}", asset),
            Route("/api/demo", demo),
            Route("/api/examples/{slug}", case),
            Route("/api/preview/{kind}", preview, methods=["POST"]),
            Route("/api/analyse", analyse, methods=["POST"]),
            Route("/healthz", health),
        ],
        middleware=[Middleware(Guard)],
        exception_handlers={HTTPException: error},
    )
