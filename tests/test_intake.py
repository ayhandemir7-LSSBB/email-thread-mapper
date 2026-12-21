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


def test_pdf_print_banner_and_footers():
    data = make_pdf(
        "Gmail - Crossing\nCrossing\n2 messages\nOperator <op@example.invalid> Wed, Mar 3, 2021 at 9:30 AM\nTo: team@example.invalid\nAgreed\nhttps://mail.google.com/mail/u/0/print 1/2",
        "Gmail - Crossing\nCity <city@example.invalid> Tue, Mar 2, 2021 at 9:30 AM\nTo: op@example.invalid\nCan we proceed?\n2/2",
    )
    thread = read_thread("pdf", data)
    assert thread.subject == "Crossing"
    assert [m.body for m in thread.messages] == ["Can we proceed?", "Agreed"]
    assert thread.messages[0].pages == [2]


def test_pdf_outlook_without_colons():
    data = make_pdf(
        "Outlook\nCrossing\nFrom Operator\nDate Mar 10\nTo Team\nAgreed\nFrom: City PM\nSent: Mar 3\nMay we proceed?"
    )
    thread = read_thread("pdf", data)
    assert thread.subject == "Crossing"
    assert [m.sender for m in thread.messages] == ["City PM", "Operator"]


def test_page_numbers_alone_are_not_text():
    with pytest.raises(IntakeError, match="selectable"):
        read_thread("pdf", make_pdf("Page 1 of 1"))


def test_numbered_export_skips_index_but_preserves_original_references_and_pages():
    pdf = make_pdf(
        "Fictional correspondence\nThread map\nM02 Jo [A-main]\nM01 Sam [B-Site]",
        "Messages (chronological)\nM02 · Building move\nFrom: Jo\nTo: Sam <s@example.invalid>,",
        "Lee <l@example.invalid>\nCc: Pat <p@example.invalid>,\nAsh <a@example.invalid>\n"
        "Date: 2026-03-01 09:00\nIn reply to: (new thread) · Branch: A-main · Tags: intro\n"
        "Attachments: drawing.pdf\nThe move is planned.\nM01 · Gate access\nFrom: Sam",
        "Date: 2026-03-02 12:00\nIn reply to: M02 · Branch: B-Site · Tags: follow-up\n"
        "Book the gate.\nM99 · Just a line of prose",
    )
    thread = read_thread("pdf", pdf)
    first, second = thread.messages
    assert thread.subject == "Building move" and not thread.warnings
    assert (first.id, first.sender, first.date, first.pages) == (
        "M1",
        "Jo",
        "2026-03-01 09:00",
        [2, 3],
    )
    assert first.body == "The move is planned."
    assert first.printed.reference == "M02" and first.printed.branch == "A-main"
    assert (second.printed.reference, second.printed.reply_to) == ("M01", "M02")
    assert second.printed.subject == "Gate access" and second.pages == [3, 4]
    assert second.body == "Book the gate.\nM99 · Just a line of prose"


def test_printed_recipients_need_a_confirming_header():
    pdf = make_pdf(
        "From: Sam\nTo: Ben,\nBea <bea@example.invalid>\nSent: 1 Mar 2025\n"
        "Please call.\nFrom: Lee\nDate: 2 Mar 2025\nTo: Sam\n"
        "Write to help@example.invalid for support.\nThread map\nMessages (chronological)\n"
        "M03 · Flight\nFrom: Pat\nDate: 3 Mar 2025\nLanding soon."
    )
    a, b, c = read_thread("pdf", pdf).messages
    assert a.date == "1 Mar 2025" and a.body == "Please call."
    assert (
        b.body == "Write to help@example.invalid for support.\nThread map\nMessages (chronological)"
    )
    assert c.body == "Landing soon."


def test_unmarked_intro_and_routing_prose_are_not_discarded():
    pdf = make_pdf(
        "Review this round.\nM28 · Workshop\nFrom: Alex\nDate: May 3\n"
        "In reply to: your question about the schedule.\nAttachments: none"
    )
    intro, mail = read_thread("pdf", pdf).messages
    assert intro.body == "Review this round."
    assert mail.printed.branch is None and mail.body.startswith("In reply to:")
    assert mail.body.endswith("Attachments: none")
