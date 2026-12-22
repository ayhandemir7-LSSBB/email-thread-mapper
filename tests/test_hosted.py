"""Only fictional content. Never contact an external provider."""

import secrets
from unittest.mock import Mock

import pytest
from starlette.testclient import TestClient

from app import hosted, service
from app.analysis import EXAMPLES, example
from scripts.check_deployment import check_previews

SITE = "https://mapper.test"
PDF = (EXAMPLES / "main-st.pdf").read_bytes()
TEXT = (EXAMPLES / "main-st.txt").read_bytes()


@pytest.fixture
def config(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", SITE)
    code = secrets.token_urlsafe(32)
    monkeypatch.setenv("MAPPER_ACCESS_CODE", code)
    return code


@pytest.fixture
def client(config):
    with TestClient(hosted.create_app(), base_url=SITE, headers={"origin": SITE}) as c:
        yield c


def unlock(client, code):
    r = client.post("/login", data={"code": code}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/workspace"
    cookie = r.headers["set-cookie"].lower()
    assert "secure" in cookie and "httponly" in cookie and "samesite=strict" in cookie
    assert code not in cookie


def test_host_fails_closed(monkeypatch):
    monkeypatch.delenv("MAPPER_ACCESS_CODE", raising=False)
    with pytest.raises(RuntimeError, match="MAPPER_ACCESS_CODE"):
        hosted.create_app()


def test_public_can_always_explore_only_the_fixed_example(client, config):
    assert client.get("/healthz").json() == {"status": "ok"}
    assert 'data-mode="public"' in client.get("/").text
    page = client.get("/workspace")
    assert 'type="password"' in page.text and "mapper.js" not in page.text
    assert "no-store" in page.headers["cache-control"]
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    assert client.get("/api/demo").json() == service.exchange({"op": "demo"})
    assert client.get("/assets/main-st.pdf").content == PDF
    for path in ("/", "/workspace", "/assets/mapper.js", "/api/demo"):
        assert config not in client.get(path).text
    for path in ("/assets/hosted.py", "/config", "/gradio_api/component_server/", "/.env"):
        assert client.get(path).status_code == 404
    assert client.post("/api/demo", json={}).status_code == 405
    assert client.post("/api/preview/text", content=TEXT).status_code == 401
    assert client.post("/api/analyse", json={"consent": True}).status_code == 401


def test_session_and_origin(client, config):
    assert client.post("/login", data={"code": "wrong"}).status_code == 401
    foreign = {"origin": "https://unrelated.test"}
    assert client.post("/login", data={"code": config}, headers=foreign).status_code == 403
    unlock(client, config)
    token = client.cookies.get(hosted.COOKIE)
    assert 'data-mode="workspace"' in client.get("/workspace").text
    assert client.post("/api/preview/pdf", headers=foreign, content=PDF).status_code == 403
    assert client.post("/logout").status_code == 200
    assert hosted.COOKIE not in client.cookies
    client.cookies.set(hosted.COOKIE, token)
    assert client.post("/api/preview/pdf", content=PDF).status_code == 401


@pytest.mark.parametrize("kind", ["pdf", "eml", "text"])
def test_private_preview_without_provider(client, config, kind, monkeypatch, caplog):
    external = Mock()
    monkeypatch.setattr(service, "extract", external)
    unlock(client, config)
    data = {"pdf": PDF, "text": TEXT, "eml": TEXT}[kind]
    response = client.post("/api/preview/" + kind, content=data)
    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
    result = response.json()
    assert len(result["thread"]["messages"]) == 8
    assert not result.get("sample")
    assert result["ready"] is False
    assert "Crossing gates fail" not in caplog.text
    payload = {"thread": result["thread"], "consent": True}
    assert client.post("/api/analyse", json=payload).status_code == 503
    external.assert_not_called()


def test_sample_preview_is_private_and_never_uses_ai(client, config, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-only")
    external = Mock()
    monkeypatch.setattr(service, "extract", external)
    assert client.post("/api/preview/sample").status_code == 401
    unlock(client, config)
    assert client.post("/api/preview/sample", content=PDF).status_code == 413
    # Even if the previous upload was the same PDF, switching to the sample
    # must invalidate the previous authorisation to request analysis.
    previous = client.post("/api/preview/pdf", content=PDF).json()
    assert previous["ready"] and not previous.get("sample")
    sample = client.post("/api/preview/sample").json()
    assert sample == {"thread": previous["thread"], "sample": True, "ready": False}
    payload = {"thread": sample["thread"], "consent": True}
    assert client.post("/api/analyse", json=payload).status_code == 409
    external.assert_not_called()


def test_sample_requires_a_matching_timeline(client, config, monkeypatch):
    async def wrong_pdf(kind, data):
        assert kind == "pdf" and data == PDF
        return {"thread": {"messages": []}}

    monkeypatch.setattr(hosted, "parse_private", wrong_pdf)
    unlock(client, config)
    response = client.post("/api/preview/sample")
    assert response.status_code == 503
    assert "thread" not in response.json()


def test_release_check_covers_all_formats(client, config):
    seen = set()

    def request(path, expected, data):
        assert path.startswith("/api/preview/")
        seen.add(path.rsplit("/", 1)[1])
        response = client.post(path, content=data)
        assert response.status_code == expected
        return response.content

    unlock(client, config)
    check_previews(request, client.get("/api/demo").json()["thread"])
    assert seen == {"sample", "pdf", "eml", "text"}


def test_only_confirmed_current_preview_can_be_mapped(client, config, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-only")
    external = Mock(return_value=example()[1])
    monkeypatch.setattr(service, "extract", external)
    unlock(client, config)
    thread = client.post("/api/preview/pdf", content=PDF).json()["thread"]
    payload = {"thread": thread, "consent": True}
    for false_consent in (False, None, "true", 1):
        assert (
            client.post("/api/analyse", json={**payload, "consent": false_consent}).status_code
            == 400
        )
    assert client.post("/api/analyse", json={**payload, "thread": {}}).status_code == 409
    external.assert_not_called()
    for _ in range(5):
        assert client.post("/api/analyse", json=payload).status_code == 200
    assert client.post("/api/analyse", json=payload).status_code == 429
    assert external.call_count == 5
    unlock(client, config)
    assert client.post("/api/analyse", json=payload).status_code == 409


def test_diagnostics_stay_server_side_and_require_a_valid_preview(
    client, config, monkeypatch, caplog
):
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-only")
    external = Mock(side_effect=RuntimeError("Private-Example-Token"))
    monkeypatch.setattr(service, "extract", external)
    unlock(client, config)
    thread = client.post("/api/preview/text", content=TEXT).json()["thread"]
    payload = {"thread": thread, "consent": True}
    assert client.post("/api/analyse", json={**payload, "consent": False}).status_code == 400
    assert client.post("/api/analyse", json={**payload, "thread": {}}).status_code == 409
    assert not caplog.messages
    result = client.post("/api/analyse", json=payload)
    assert result.status_code == 400 and set(result.json()) == {"error"}
    assert "unexpected" not in result.text
    assert "Private-Example-Token" not in result.text + caplog.text
    assert caplog.messages == ["AI analysis failed [unexpected]"]
    external.assert_called_once()


def test_separate_guest_and_expired_session(config, monkeypatch):
    code = secrets.token_urlsafe(32)
    monkeypatch.setenv("MAPPER_GUEST_TEST", code)
    monkeypatch.setattr(hosted, "TTL", -1)
    with TestClient(hosted.create_app(), base_url=SITE, headers={"origin": SITE}) as c:
        unlock(c, code)
        assert c.post("/api/preview/pdf", content=PDF).status_code == 401


def test_reject_large_or_unsupported_before_parse(client, config, monkeypatch):
    unlock(client, config)
    parser = Mock()
    monkeypatch.setattr(hosted, "parse_private", parser)
    assert client.post("/api/preview/zip", content=b"test").status_code == 400
    assert client.post("/api/preview/text", content=b"a" * 800_000).status_code == 413
    parser.assert_not_called()


def test_login_rate_limit(client, config):
    for _ in range(30):
        assert client.post("/login", data={"code": "incorrect"}).status_code == 401
    assert client.post("/login", data={"code": config}).status_code == 429


@pytest.mark.parametrize("slug", ["harbour", "quay", "cedar"])
def test_public_long_examples_are_fixed_and_downloadable(client, slug):
    from app.intake import read_thread

    result = client.get("/api/examples/" + slug).json()
    assert result["fictional"] and len(result["thread"]["messages"]) == 24
    assert "brief" not in result and "expected" not in result
    attachment = client.get("/assets/" + slug + ".eml")
    assert attachment.headers["content-type"].startswith("message/rfc822")
    assert read_thread("eml", attachment.content).model_dump() == result["thread"]
    assert client.post("/api/examples/" + slug, content=b"synthetic").status_code == 405
    assert client.get("/api/examples/expected.json").status_code == 404
    assert client.get("/assets/expected.json").status_code == 404


def test_public_bookmark_icons(client):
    for path in ("/", "/workspace"):
        head = client.get(path).text.split("</head>")[0]
        assert 'href="/apple-touch-icon.png?v=2"' in head
        assert 'href="/favicon.png?v=2"' in head
    for name, size in (("favicon.png", 64), ("favicon.ico", 64), ("apple-touch-icon.png", 180)):
        response = client.get("/" + name)
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
        assert response.content.startswith(b"\x89PNG")
        assert response.content[16:24] == size.to_bytes(4, "big") * 2
