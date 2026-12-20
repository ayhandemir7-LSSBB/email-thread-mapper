"""Stateless operations used by the local Gradio component."""

import base64
import os

from pydantic import ValidationError

from .analysis import example, extract
from .intake import MAX_BYTES, IntakeError, Thread, read_thread


def exchange(request: dict) -> dict:
    """Return display-safe data. Do not retain the thread or return raw exceptions."""
    try:
        if not isinstance(request, dict):
            raise IntakeError("Invalid request. Start again.")
        operation = request.get("op")
        if operation == "demo":
            thread, brief = example()
            return {"thread": thread.model_dump(), "brief": brief.model_dump(), "demo": True}
        if operation == "preview":
            kind = request.get("kind")
            content = request.get("content")
            if not isinstance(content, str) or len(content) > 4 * ((MAX_BYTES + 2) // 3):
                raise IntakeError("Choose a single file up to 12 MiB.")
            data = content.encode() if kind == "text" else base64.b64decode(content, validate=True)
            thread = read_thread(kind, data)
            return {
                "thread": thread.model_dump(),
                "ready": bool(os.getenv("OPENAI_API_KEY", "").strip()),
            }
        if operation == "analyse":
            if request.get("consent") is not True:
                raise IntakeError("Confirm that you can send this text to OpenAI first.")
            if not os.getenv("OPENAI_API_KEY", "").strip():
                raise IntakeError("Set OPENAI_API_KEY and restart, or open the example.")
            thread = Thread.model_validate(request["thread"])
            brief = extract(thread, consent=True)
            return {"brief": brief.model_dump()}
        raise IntakeError("Unknown action. Start again.")
    except IntakeError as exc:
        return {"error": str(exc)}
    except (ValueError, ValidationError, KeyError):
        return {
            "error": "Could not verify the input or its evidence. Check the source text and try again."
        }
    except Exception:
        return {
            "error": "Analysis did not finish. Check your connection, API key and model access."
        }
