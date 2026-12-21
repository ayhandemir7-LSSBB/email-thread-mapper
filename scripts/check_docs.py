"""Check tracked Markdown links, section references and embedded screenshot paths offline."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = re.compile(r"""!?\[[^\]]*\]\(([^)]+)\)|<img\b[^>]*?\bsrc=["']([^"']+)["']""")
HEADING = re.compile(r"^#{1,6}\s+(.+)$", re.MULTILINE)


def headings(path: Path) -> set[str]:
    return {
        re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
        for h in HEADING.findall(path.read_text(encoding="utf-8"))
    }


def check() -> None:
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    tracked = {ROOT / name for name in paths if name}
    dirs = {parent for file in tracked for parent in file.parents if parent.is_relative_to(ROOT)}
    docs = sorted(file for file in tracked if file.suffix.lower() == ".md")
    issues = []
    count = 0
    for doc in docs:
        source = doc.read_text(encoding="utf-8")
        for match in REFERENCE.finditer(source):
            ref = match[1] or match[2]
            link = urlsplit(ref)
            if link.netloc or link.scheme:
                continue
            count += 1
            path = (doc.parent / unquote(link.path)).resolve() if link.path else doc
            missing = path not in tracked | dirs or not path.exists()
            if not missing and link.fragment and path.suffix == ".md":
                missing = unquote(link.fragment) not in headings(path)
            if missing:
                issues.append(f"{doc.relative_to(ROOT)} links to missing target {ref}")
    if issues:
        raise SystemExit("\n".join(issues))
    print(f"Checked {count} local references across {len(docs)} Markdown files.")


if __name__ == "__main__":
    check()
