from unittest.mock import Mock

import pytest

from app import service
from app.analysis import example
from app.service import exchange


@pytest.mark.parametrize("consent", [None, False, 1, "true", "false"])
def test_opt_in_is_required(monkeypatch, consent):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    external = Mock()
    monkeypatch.setattr(service, "extract", external)
    result = exchange({"op": "analyse", "consent": consent, "thread": example()[0].model_dump()})
    assert "error" in result
    external.assert_not_called()


def test_preview_never_calls_model_or_writes_content(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.chdir(tmp_path)
    external = Mock()
    monkeypatch.setattr(service, "extract", external)
    text = "From: City PM\nDate: Apr 4\nPrivate-Example-Token"
    result = exchange({"op": "preview", "kind": "text", "content": text})
    assert result["ready"]
    assert result["thread"]["messages"][0]["body"] == "Private-Example-Token"
    assert "Private-Example-Token" not in caplog.text
    assert not list(tmp_path.iterdir())
    external.assert_not_called()


def test_provider_exceptions_do_not_echo_data(monkeypatch, caplog):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    external = Mock(side_effect=RuntimeError("Private-Example-Token"))
    monkeypatch.setattr(service, "extract", external)
    result = exchange({"op": "analyse", "thread": example()[0].model_dump(), "consent": True})
    assert "error" in result and "Private-Example-Token" not in str(result) + caplog.text
    external.assert_called_once()


def test_bad_files_and_actions_are_handled():
    for payload in [
        {"op": "preview", "kind": "pdf", "content": "?"},
        {"op": "preview", "kind": "eml", "content": None},
        None,
        {"op": "send"},
    ]:
        assert "error" in exchange(payload)
