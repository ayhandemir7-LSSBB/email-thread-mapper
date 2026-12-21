"""Verify the hosted pilot without making a model request or sending customer data."""

import argparse
import getpass
import json
from collections.abc import Callable
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener

SITE = "https://email-thread-mapper.onrender.com"
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
PREVIEWS = ("sample", "pdf", "eml", "text")


def check_previews(request: Callable[[str, int, bytes], bytes], expected: dict) -> None:
    text = (EXAMPLES / "main-st.txt").read_bytes()
    eml = b'MIME-Version: 1.0\nContent-Type: text/plain; charset="utf-8"\n' + text
    data = {
        "sample": b"",
        "pdf": (EXAMPLES / "main-st.pdf").read_bytes(),
        "eml": eml.replace(b"\n", b"\r\n"),
        "text": text,
    }
    for kind in PREVIEWS:
        result = json.loads(request("/api/preview/" + kind, 200, data[kind]))
        if bool(result.get("sample")) != (kind == "sample") or (
            kind == "sample" and result.get("ready") is not False
        ):
            raise SystemExit(f"Unexpected sample mode for {kind}")
        thread = result.get("thread", {})
        messages = expected["messages"]
        if kind in {"eml", "text"}:
            messages = [{**message, "pages": []} for message in messages]
        if thread.get("subject") != expected["subject"] or thread.get("messages") != messages:
            raise SystemExit(f"The {kind} preview did not match the sample timeline")
        print(f"Verified eight messages in {kind} preview.", flush=True)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(sign_in: bool = False) -> None:
    client = build_opener(NoRedirect(), HTTPCookieProcessor(CookieJar()))

    def request(path: str, expected: int, data: bytes | None = None) -> bytes:
        headers = {"Origin": SITE} if data is not None else {}
        if path.startswith("/api/preview/"):
            headers["Content-Type"] = {
                "pdf": "application/pdf",
                "text": "text/plain; charset=UTF-8",
                "eml": "message/rfc822",
                "sample": "application/octet-stream",
            }[path.rsplit("/", 1)[1]]
        req = Request(SITE + path, data=data, headers=headers)
        try:
            response = client.open(req, timeout=100)
        except HTTPError as exc:
            response = exc
        with response:
            if response.status != expected:
                raise SystemExit(f"{path} returned {response.status}, expected {expected}")
            if "no-store" not in response.headers.get("Cache-Control", ""):
                raise SystemExit(f"Check response caching on {path}")
            return response.read()

    if json.loads(request("/healthz", 200)).get("status") != "ok":
        raise SystemExit("Service has not passed readiness")
    demo = json.loads(request("/api/demo", 200))
    if not demo.get("demo") or len(demo["thread"]["messages"]) != 8:
        raise SystemExit("The public fixture changed")
    if b'data-mode="public"' not in request("/", 200):
        raise SystemExit("Public view missing")
    if b'data-mode="login"' not in request("/workspace", 200):
        raise SystemExit("Sign-in form missing")
    for kind in PREVIEWS:
        request("/api/preview/" + kind, 401, b"")
    request("/api/analyse", 401, b"")
    print("Public example, sign-in page and signed-out checks passed.", flush=True)
    if not sign_in:
        return

    credentials = {
        "username": input("Workspace username ").strip(),
        "password": getpass.getpass("Workspace password (hidden) "),
    }
    request("/login", 303, urlencode(credentials).encode())
    del credentials
    try:
        if b'data-mode="workspace"' not in request("/workspace", 200):
            raise SystemExit("Private page did not open")
        check_previews(request, demo["thread"])
    finally:
        request("/logout", 303, b"")
    request("/api/preview/text", 401, b"")
    print("Signed out. Preview requires a new sign-in.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sign-in", action="store_true", help="Check login and private preview")
    check(parser.parse_args().sign_in)
