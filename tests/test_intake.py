from email.message import EmailMessage
from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfWriter
from reportlab.pdfgen.canvas import Canvas

from app.intake import IntakeError, read_thread

ROOT = Path(__file__).parents[1] / "examples"
EXAMPLE = (ROOT / "main-st.txt").read_bytes()


def make_pdf(*pages):
    stream = BytesIO()
    canvas = Canvas(stream)
    for page in pages:
        t = canvas.beginText(30, 750)
        t.textLines(page)
        canvas.drawText(t)
        canvas.showPage()
    canvas.save()
    return stream.getvalue()


def test_printed_pdf_and_eml_match_paste():
    original = read_thread("text", EXAMPLE)
    assert len(original.messages) == 8
    assert [m.date for m in original.messages] == [
        "Mar 3",
        "Mar 10",
        "Mar 18",
        "Mar 21",
        "Mar 28",
        "Apr 4",
        "Apr 9",
        "Apr 16",
    ]
    printed = read_thread("pdf", (ROOT / "main-st.pdf").read_bytes())
    # The sample has no years. Build an EML envelope with this quoted history.
    eml = EmailMessage()
    eml["From"] = "Your team"
    eml["Subject"] = original.subject
    eml.set_content(EXAMPLE.decode().split("\n\n", 1)[1])
    raw = eml.as_bytes().replace(b"Subject:", b"Date: Apr 16\nSubject:", 1)
    for thread in (printed, read_thread("eml", raw)):
        assert thread.subject == original.subject
        assert [(m.id, m.date, m.sender, m.body) for m in thread.messages] == [
            (m.id, m.date, m.sender, m.body) for m in original.messages
        ]
    assert printed.messages[0].pages == [2]
    assert printed.messages[-1].pages == [1]


def test_cross_page_and_partial_coverage():
    thread = read_thread("pdf", make_pdf("From: Utility\nSent: Mar 28\nNeeds", "", "a city permit"))
    assert len(thread.messages) == 1
    assert thread.messages[0].pages == [1, 3]
    assert "a city permit" in thread.messages[0].body
    assert any("Page 2" in w for w in thread.warnings)


def test_locked():
    pdf = PdfWriter()
    pdf.add_blank_page(150, 150)
    pdf.encrypt("fictional")
    stream = BytesIO()
    pdf.write(stream)
    with pytest.raises(IntakeError, match="locked"):
        read_thread("pdf", stream.getvalue())


@pytest.mark.parametrize(
    ("kind", "raw", "expected"),
    [
        ("pdf", make_pdf(""), "selectable"),
        ("pdf", b"fake", "readable"),
        ("pdf", b"%PDF-1.6", "read"),
        ("text", b"", "nonempty"),
        ("msg", b"unknown", "PDF"),
        ("eml", b"unknown", "email"),
    ],
)
def test_bad_input(kind, raw, expected):
    with pytest.raises(IntakeError, match=expected):
        read_thread(kind, raw)


def test_repeated_quotes_and_inline():
    prior = "> From: City PM\n> Sent: Mar 3\n> Problem\n"
    thread = read_thread("text", ("From: Team\nDate: Apr 9\nReply\n" + prior + prior).encode())
    assert len(thread.messages) == 2
    assert any("collapsed" in w for w in thread.warnings)
    assert thread.messages[0].body == "Problem"


def test_gmail():
    source = (
        b"Thanks\nOn Wed, Mar 3, 2021 at 09:00 City PM <city@example.invalid> wrote:\n> Upgrade?"
    )
    result = read_thread("text", source)
    assert result.messages[0].sender is None
    assert result.messages[1].sender == "City PM <city@example.invalid>"
    assert result.messages[1].date == "Wed, Mar 3, 2021 at 09:00"


def test_html_and_attachment():
    email = EmailMessage()
    email["From"] = "user@example.invalid"
    email["Subject"] = "Crossing"
    email.set_content(
        "<p>Reply</p><div><b>From:</b> Operator<br><b>Date:</b> Mar 3<br>Original body</div>",
        subtype="html",
    )
    email.add_attachment(
        b"do not include", maintype="application", subtype="octet-stream", filename="notes.txt"
    )
    thread = read_thread("eml", email.as_bytes())
    assert [m.body for m in thread.messages] == ["Reply", "Original body"]


def test_uncertain_date_does_not_invent_order():
    thread = read_thread(
        "text", b"From: A\nDate: 04/01/2026\nAnswer\nFrom: B\nDate: 01/04/2026\nQuestion"
    )
    assert thread.messages[0].sender == "A"
    assert any("Source order" in w for w in thread.warnings)
