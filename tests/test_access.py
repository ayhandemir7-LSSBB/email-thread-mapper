"""Owner sign-in, invitation fallback and session privacy."""

import secrets

import pytest
from starlette.testclient import TestClient

from app.access import HASHER
from app.hosted import COOKIE, create_app

HOST = "https://mapper.test"


@pytest.fixture
def owner(monkeypatch):
    username = secrets.token_hex(8)
    password = secrets.token_urlsafe(27) + "+! €"
    code = secrets.token_urlsafe(32)
    verifier = HASHER.hash(password)
    monkeypatch.setenv("MAPPER_USERNAME", username)
    monkeypatch.setenv("MAPPER_PASSWORD_HASH", verifier)
    monkeypatch.setenv("MAPPER_ACCESS_CODE", code)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", HOST)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    return {"username": username, "password": password}, code, verifier


def test_username_and_password_work_and_logout(owner, caplog):
    form, code, verifier = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        before = client.get("/workspace")
        assert 'name="username"' in before.text and 'name="password"' in before.text
        assert 'name="code"' in before.text and "<details open" not in before.text
        signed_in = client.post("/login", data=form)
        assert 'data-mode="workspace"' in signed_in.text
        assert COOKIE in client.cookies
        preview = client.post("/api/preview/text", content=b"Synthetic test input")
        assert preview.status_code == 200 and not preview.json()["ready"]
        client.post("/logout")
        assert client.post("/api/preview/text", content=b"Synthetic").status_code == 401
        assert 'data-mode="workspace"' in client.post("/login", data={"code": code}).text
        for secret in (*form.values(), code, verifier):
            assert secret not in caplog.text + before.text + signed_in.text


def test_bad_password_and_username_get_same_error(owner):
    form, code, _ = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        responses = [
            client.post("/login", data=value)
            for value in [
                {**form, "username": "different"},
                {**form, "password": "different"},
                {"password": form["password"]},
                {**form, "code": code},
                {"username": form["username"], "password": ""},
            ]
        ]
        assert {r.status_code for r in responses} == {401}
        assert len({r.text for r in responses}) == 1
        assert COOKIE not in client.cookies


def test_password_attempts_are_limited_separately(owner):
    form, code, _ = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        for _ in range(6):
            assert client.post("/login", data={"username": "fictional"}).status_code == 401
        assert client.post("/login", data=form).status_code == 429
        assert client.post("/login", data={"code": code}, follow_redirects=False).status_code == 303


@pytest.mark.parametrize("value", ["", "invalid-hash"])
def test_partial_password_config_fails_closed(owner, monkeypatch, value):
    monkeypatch.setenv("MAPPER_PASSWORD_HASH", value)
    with pytest.raises(RuntimeError):
        create_app()


def test_code_only_installation_keeps_working(owner, monkeypatch):
    form, code, _ = owner
    monkeypatch.delenv("MAPPER_USERNAME")
    monkeypatch.delenv("MAPPER_PASSWORD_HASH")
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        page = client.get("/workspace").text
        assert "<details open>" in page and 'action="/login" hidden' in page
        assert client.post("/login", data=form).status_code == 401
        assert client.post("/login", data={"code": code}, follow_redirects=False).status_code == 303
