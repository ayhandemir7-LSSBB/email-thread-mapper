from base64 import b64encode
from pathlib import Path

from app.service import exchange


def test_preview_and_offline_example(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    example = exchange({"op": "demo"})
    assert example["demo"] and example["brief"]["title"] == "Main St grade crossing upgrade"
    pdf = Path("examples/main-st.pdf").read_bytes()
    result = exchange({"op": "preview", "kind": "pdf", "content": b64encode(pdf).decode()})
    assert result["thread"] == example["thread"]
    assert not result["ready"]
    assert "brief" not in result
    assert "error" in exchange({"op": "analyse", "consent": True, "thread": result["thread"]})
