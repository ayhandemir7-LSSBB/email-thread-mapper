"""Build three portable, synthetic case files. Run from the repository root."""

import argparse
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

CASES = Path(__file__).resolve().parents[1] / "benchmarks" / "v1"
NAMES = {"harbour": "Harbour-Road", "quay": "North-Quay", "cedar": "Cedar-Depot"}


def exports(slug: str) -> tuple[bytes, bytes, bytes]:
    """Build PDF and EML independently of the parser under test."""
    from io import BytesIO

    text = (CASES / "threads" / f"{slug}.txt").read_bytes()
    prefix = b"MIME-Version: 1.0\nContent-Type: text/plain; charset=us-ascii\n"
    eml = (prefix + text).replace(b"\n", b"\r\n")
    records = re.split(r"\n\n(?=From: )", text.decode("ascii").strip())
    output = BytesIO()
    c = Canvas(output, pagesize=A4, invariant=1)
    c.setTitle(f"{NAMES[slug].replace('-', ' ')} | Fictional email thread")
    c.setAuthor("Email Thread Mapper")
    width, height = A4
    pages = (len(records) + 2) // 3
    accent = HexColor({"harbour": "#176197", "quay": "#007765", "cedar": "#6B52AE"}[slug])
    for page in range(pages):
        c.setStrokeColor(accent)
        c.setLineWidth(4)
        c.line(34, height - 28, width - 34, height - 28)
        for i, record in enumerate(records[page * 3 : page * 3 + 3]):
            header, body = record.split("\n\n", 1)
            fields = header.splitlines()
            y = height - 57 - 256 * i
            c.setFillColor(HexColor("#112741"))
            c.setFont("Helvetica-Bold", 13)
            c.drawString(43, y, fields[0])
            c.setFillColor(accent)
            c.setFont("Helvetica-Bold", 11)
            c.drawString(43, y - 36, fields[2])
            c.setFillColor(HexColor("#48617B"))
            c.setFont("Helvetica", 10)
            c.drawString(43, y - 18, fields[1])
            c.drawString(43, y - 52, fields[3])
            c.setFillColor(HexColor("#192D44"))
            c.setFont("Helvetica", 12)
            lines = simpleSplit(body, "Helvetica", 12, width - 90)
            if len(lines) > 8:
                raise ValueError("Body would overflow")
            for j, line in enumerate(lines):
                c.drawString(43, y - 79 - j * 17, line)
            c.setLineWidth(1)
            c.setStrokeColor(HexColor("#CFDCE7"))
            c.line(35, y - 222, width - 35, y - 222)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(accent)
        c.drawRightString(width - 34, 26, f"Page {page + 1} / {pages}")
        c.showPage()
    c.save()
    return text, eml, output.getvalue()


def pack(target: Path) -> None:
    target.mkdir(exist_ok=True, parents=True)
    with ZipFile(target / "Thread-Mapper-Examples.zip", "w", ZIP_DEFLATED) as z:
        for slug, name in NAMES.items():
            for kind, data in zip(("txt", "eml", "pdf"), exports(slug), strict=True):
                z.writestr(f"{name}.{kind}", data)
                if kind == "pdf":
                    (target / f"{name}.pdf").write_bytes(data)
        z.writestr(
            "Start-here.txt",
            "Email Thread Mapper | Three fictional conversations, 24 messages each\n\n"
            "Open https://email-thread-mapper.onrender.com/workspace and sign in.\n"
            "Choose a PDF or EML file, or paste the contents of a TXT file.\n"
            "Select Review messages, then Build quick map. No API key is needed.\n"
            "Each format contains the same conversation. Choose one format per test.\n"
            "Use the optional AI button only with permission and API billing in place.\n",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    pack(parser.parse_args().folder)
