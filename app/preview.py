"""One private upload per short-lived process. The host supplies no app secrets."""

import sys


def main() -> None:
    if sys.platform == "linux":
        import resource

        memory = 240 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
        resource.setrlimit(resource.RLIMIT_CPU, (8, 8))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    import json

    from .intake import MAX_BYTES, IntakeError, read_thread

    try:
        thread = read_thread(sys.argv[1], sys.stdin.buffer.read(MAX_BYTES + 1))
        result = {"thread": thread.model_dump()}
    except IntakeError as exc:
        result = {"error": str(exc)}
    except Exception:
        result = {"error": "Could not read the conversation. Try a shorter export or paste text."}
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode())


if __name__ == "__main__":
    main()
