"""Owner sign-in, invitation fallback and session privacy."""

import secrets
from urllib.parse import urlencode

import pytest
from bs4 import BeautifulSoup
from starlette.testclient import TestClient

from app.access import HASHER, OWNER, Access
from app.hosted import COOKIE, create_app

HOST = "https://mapper.test"


@pytest.fixture
def owner(monkeypatch):
    password = secrets.token_urlsafe(27) + "+! €"
    code = secrets.token_urlsafe(32)
    verifier = HASHER.hash(password)
    monkeypatch.delenv("MAPPER_USERNAME", raising=False)
    monkeypatch.setenv("MAPPER_PASSWORD_HASH", verifier)
    monkeypatch.setenv("MAPPER_ACCESS_CODE", code)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", HOST)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    return {"password": password}, code, verifier


def test_password_only_form_and_logout(owner, caplog):
    form, code, verifier = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        before = client.get("/workspace")
        page = BeautifulSoup(before.text, "html.parser")
        username = page.select_one("#username")
        assert username and not username.has_attr("required") and not username.has_attr("name")
        assert "optional" in page.select_one('label[for="username"]').text
        assert page.select_one('input[name="password"][required]')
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


@pytest.mark.parametrize("username", [None, "", "   ", "a different name", "Özge + 李"])
def test_any_or_missing_username_works_with_legacy_configuration(owner, monkeypatch, username):
    form, _, _ = owner
    monkeypatch.setenv("MAPPER_USERNAME", "previous-name")
    if username is not None:
        form["username"] = username
    assert Access().verify(urlencode(form).encode()) == OWNER
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        assert 'data-mode="workspace"' in client.post("/login", data=form).text
        assert COOKIE in client.cookies


def test_invalid_or_missing_password_stays_locked(owner):
    form, code, _ = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        responses = [
            client.post("/login", data=value)
            for value in [
                {"username": "different"},
                {"username": "any", "password": "incorrect"},
                {"password": "incorrect"},
                {**form, "code": code},
                {"username": "", "password": ""},
                {"password": [form["password"], "another"]},
            ]
        ]
        assert {r.status_code for r in responses} == {401}
        assert len({r.text for r in responses}) == 1
        assert COOKIE not in client.cookies


def test_changing_usernames_does_not_reset_password_limits(owner):
    form, code, _ = owner
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        for i in range(6):
            attempt = {"username": f"fictional-{i}", "password": "incorrect"}
            assert client.post("/login", data=attempt).status_code == 401
        assert client.post("/login", data=form).status_code == 429
        assert client.post("/login", data={"code": code}, follow_redirects=False).status_code == 303


def test_invalid_password_hash_fails_closed(owner, monkeypatch):
    monkeypatch.setenv("MAPPER_PASSWORD_HASH", "invalid-hash")
    with pytest.raises(RuntimeError):
        create_app()


@pytest.mark.parametrize("value", [None, ""])
def test_code_only_installation_keeps_working(owner, monkeypatch, value):
    form, code, _ = owner
    if value is None:
        monkeypatch.delenv("MAPPER_PASSWORD_HASH")
    else:
        monkeypatch.setenv("MAPPER_PASSWORD_HASH", value)
    with TestClient(create_app(), base_url=HOST, headers={"origin": HOST}) as client:
        page = client.get("/workspace").text
        assert "<details open>" in page and 'action="/login" hidden' in page
        assert client.post("/login", data=form).status_code == 401
        assert client.post("/login", data={"code": code}, follow_redirects=False).status_code == 303
