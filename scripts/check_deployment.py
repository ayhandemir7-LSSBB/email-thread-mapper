"""Verify the hosted pilot without making a model request or sending customer data."""

import argparse
import getpass
import json
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener

SITE = "https://email-thread-mapper.onrender.com"
SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "main-st.pdf"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(sign_in: bool = False) -> None:
    client = build_opener(NoRedirect(), HTTPCookieProcessor(CookieJar()))

    def request(path: str, expected: int, data: bytes | None = None) -> bytes:
        headers = {"Origin": SITE} if data is not None else {}
        if path == "/api/preview/pdf":
            headers["Content-Type"] = "application/pdf"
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
    request("/api/preview/text", 401, b"")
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
        result = json.loads(request("/api/preview/pdf", 200, SAMPLE.read_bytes()))
        if result.get("thread") != demo["thread"]:
            raise SystemExit("The private sample preview did not match the example")
        print("Signed in and recovered all eight sample messages.")
    finally:
        request("/logout", 303, b"")
    request("/api/preview/text", 401, b"")
    print("Signed out. Preview requires a new sign-in.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sign-in", action="store_true", help="Check login and private preview")
    check(parser.parse_args().sign_in)
