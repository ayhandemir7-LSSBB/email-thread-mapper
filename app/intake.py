"""Read the supplied history without saving files or fetching remote content."""

import io
import logging
import re
import warnings
from datetime import UTC, datetime
from email import policy
from email.parser import BytesParser
from typing import Self

from bs4 import BeautifulSoup
from dateutil.parser import UnknownTimezoneWarning, parse
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pypdf import PdfReader

MAX_BYTES = 12 * 1024 * 1024
MAX_PAGES = 80
MAX_CHARS = 180_000
MAX_MESSAGES = 300


class IntakeError(ValueError):
    """Only raise with fixed user-facing text, never raw email excerpts."""


class PrintedHeader(BaseModel):
    """Source labels are distinct from the mapper's chronological IDs."""

    model_config = ConfigDict(extra="forbid")
    reference: str
    subject: str
    branch: str | None = None
    reply_to: str | None = None


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    id: str
    sender: str | None
    date: str | None
    body: str
    pages: list[int]
    printed: PrintedHeader | None = Field(default=None, exclude_if=lambda value: value is None)


class Thread(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str
    messages: list[Message]
    warnings: list[str]

    @model_validator(mode="after")
    def check_limits(self) -> Self:
        if (
            not 1 <= len(self.messages) <= MAX_MESSAGES
            or len(self.model_dump_json()) > MAX_CHARS * 3
        ):
            raise ValueError("Invalid thread size")
        for i, message in enumerate(self.messages, 1):
            if message.id != f"M{i}" or not message.body:
                raise ValueError("Invalid message")
        return self


HEADER = re.compile(r"^(From|To|Cc|Bcc|Sent|Date|Subject|Reply-To)\s*:\s*(.*)$", re.I)
NUMBERED = re.compile(r"^(M\d{1,6})\s+[·•–-]\s+(.{1,400})$", re.I)
ROUTING = re.compile(
    r"^In reply to:\s*(?:(M\d{1,6})|\(new thread\))\s*[·•|]\s*"
    r"Branch:\s*([^·•|]{1,80}?)(?:\s*[·•|]\s*Tags:.*)?$",
    re.I,
)
REPLY = re.compile(
    r"^On\s+(.+?\d{1,2}:\d{2}(?:\s*(?:am|pm))?),?\s+(.+?<[^\s<>]+@[^<>]+>)\s+wrote:\s*$", re.I
)
PLAIN_REPLY = re.compile(r"^On\s+(.+\d.*),\s*([^,]+?)\s+wrote:\s*$", re.I)
# A common Gmail print layout puts the date to the right of the sender.
PRINTED = re.compile(
    r"^(.+?<[^<>]+@[^<>]+>)\s+((?:\w{3,9},?\s+)?(?:\d{1,2}\s+\w{3,9}|\w{3,9}\s+\d{1,2}).*)$", re.I
)
DIVIDER = re.compile(
    r"^(?:[-_]{2,}\s*(?:original message|forwarded message)?\s*[-_]{2,}|begin forwarded message:)$",
    re.I,
)


def _print_lines(pages: list[str]) -> tuple[list[tuple[int, str]], str, list[str]]:
    """Only remove recognisable print furniture. Keep the original page numbers."""
    result = []
    notes = []
    subject = ""
    printed_subject = re.compile(r"^(?:[\d/.,: \-APM]+\s+)?Gmail\s+-\s+(.+)$", re.I)
    footer = re.compile(
        r"^https://(?:mail\.google\.com|outlook\.(?:office|live)\.com)/\S+\s+\d+\s*/\s*\d+$", re.I
    )
    for n, page in enumerate(pages, 1):
        content = []
        rows = page.replace("\xa0", " ").splitlines()
        for i, raw in enumerate(rows):
            line = raw.strip()
            if i < 2 and (heading := printed_subject.match(line)):
                subject = subject or heading[1]
                continue
            if i >= len(rows) - 3 and (
                re.fullmatch(r"(?:Page\s+)?\d+\s*(?:/|of)\s*\d+", line, re.I) or footer.match(line)
            ):
                continue
            if line:
                content.append(line)
        if not content:
            notes.append(f"Page {n} has no readable text. This history may be incomplete.")
        # Outlook web printouts sometimes omit colons on a complete header group.
        for j in range(len(content) - 1):
            if content[j].startswith("From ") and content[j + 1].startswith(("Date ", "Sent ")):
                for k in range(j, min(j + 6, len(content))):
                    label, _, value = content[k].partition(" ")
                    if label not in ("From", "Sent", "Date", "Subject", "To", "Cc", "Bcc"):
                        break
                    content[k] = f"{label}: {value}"
        result.extend((n, line) for line in content)
    if not result:
        raise IntakeError("No selectable text found. Use a searchable PDF or paste the thread.")
    # In a Gmail printout the subject and message count precede the first sender.
    for i, (_, line) in enumerate(result[:10]):
        if (
            re.fullmatch(r"\d+ messages?", line, re.I)
            and i + 1 < len(result)
            and PRINTED.match(result[i + 1][1])
        ):
            if i:
                subject = subject or result[i - 1][1]
            result = result[i + 1 :]
            break
        if HEADER.match(line) or PRINTED.match(line):
            break
    if (
        len(result) > 2
        and result[0][1].lower() == "outlook"
        and result[2][1].lower().startswith("from:")
    ):
        subject = subject or result[1][1]
        result = result[2:]
    # A printed index is not correspondence. Discard it only when the export
    # has both section markers and a real numbered message directly after it.
    seen_map = False
    for i, (_, line) in enumerate(result):
        if HEADER.match(line) or PRINTED.match(line):
            break
        if line.casefold() == "thread map":
            seen_map = True
        if (
            seen_map
            and line.casefold() in {"messages", "messages (chronological)"}
            and i + 2 < len(result)
            and NUMBERED.fullmatch(result[i + 1][1])
            and result[i + 2][1].lower().startswith("from:")
        ):
            result = result[i + 1 :]
            break
    return result, subject, notes


def _pdf(data: bytes) -> list[str]:
    if not data.startswith(b"%PDF-"):
        raise IntakeError("This file is not a readable PDF. Save a fresh PDF with selectable text.")
    # Parser notices may include untrusted fragments of a file.
    logging.getLogger("pypdf").setLevel(logging.CRITICAL + 1)
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise IntakeError("The PDF is locked. Choose an authorised, unlocked copy.")
        if len(reader.pages) > MAX_PAGES:
            raise IntakeError(f"Choose a PDF with at most {MAX_PAGES} pages.")
        pages = []
        size = 0
        for page in reader.pages:
            text = page.extract_text() or ""
            size += len(text)
            if size > MAX_CHARS:
                raise IntakeError("The PDF contains too much text. Export a shorter conversation.")
            pages.append(text)
    except IntakeError:
        raise
    except Exception:
        raise IntakeError("The PDF could not be read. Export again or paste the text.") from None
    if not any(p.strip() for p in pages):
        raise IntakeError("No selectable text found. Use a searchable PDF or paste the thread.")
    return pages


def _eml(data: bytes) -> str:
    try:
        mail = BytesParser(policy=policy.default).parsebytes(data)
        part = mail.get_body(preferencelist=("plain", "html"))
        if part is None or not any(k in mail for k in ("from", "date", "subject", "to")):
            raise IntakeError("No readable email body found. Save the original as EML or paste it.")
        body = part.get_content()
        if part.get_content_subtype() == "html":
            doc = BeautifulSoup(body, "html.parser")
            for tag in doc(["script", "style", "head", "template"]):
                tag.decompose()
            for br in doc.find_all("br"):
                br.replace_with("\n")
            for block in doc.find_all(["div", "p", "tr", "blockquote", "li"]):
                block.insert_before("\n")
                block.insert_after("\n")
            body = doc.get_text()
        fields = [f"{k}: {mail[k]}" for k in ("From", "Date", "Subject", "To") if mail[k]]
        return "\n".join(fields) + "\n\n" + body
    except IntakeError:
        raise
    except Exception:
        raise IntakeError("This email could not be decoded. Paste its text instead.") from None


def _time(stamp: str | None):
    if not stamp or len(stamp) > 180:
        return None
    stamp = re.sub(r"\s+(?:at|um)\s+", " ", stamp, flags=re.I).strip(", ")
    if not re.search(r"\d", stamp) or re.match(r"^\d{1,2}[/-]\d{1,2}[/-]", stamp):
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", UnknownTimezoneWarning)
            # A common placeholder sorts month/day when all messages omit the year.
            # It is never displayed or supplied as a date.
            moment = parse(stamp, default=datetime(2000, 1, 1))
        aware = moment.tzinfo is not None
        if aware:
            moment = moment.astimezone(UTC).replace(tzinfo=None)
        return bool(re.search(r"\b(?:19|20)\d{2}\b", stamp)), aware, moment
    except (ValueError, OverflowError, UnknownTimezoneWarning):
        return None


def _start(lines: list[tuple[int, str]], i: int, *, pdf: bool = False):
    """Recognise a header group without turning every 'From:' in prose into a split."""
    value = lines[i][1]
    if value.lower().startswith("on ") and len(value) < 800:
        for end in range(i + 1, min(i + 4, len(lines)) + 1):
            sentence = " ".join(line for _, line in lines[i:end])
            if len(sentence) > 1000:
                break
            match = REPLY.match(sentence) or PLAIN_REPLY.match(sentence)
            if match:
                stamp, sender = match.groups()
                return end, {"from": sender, "date": stamp.rstrip(",")}
    if len(value) < 800 and (printed := PRINTED.match(value)):
        end = i + 1
        while end < len(lines) and lines[end][1].lower().startswith(("to:", "cc:", "bcc:")):
            end += 1
        return end, {"from": printed[1], "date": printed[2]}
    title = NUMBERED.fullmatch(value) if pdf else None
    if title and i + 1 < len(lines) and lines[i + 1][1].lower().startswith("from:"):
        i += 1
        value = lines[i][1]
    else:
        title = None
    first = HEADER.match(value)
    if not first or first[1].lower() not in ("from", "sent", "date", "subject"):
        return None
    fields = {}
    end = i
    while end < min(len(lines), i + 16):
        row = lines[end][1]
        if not row:
            end += 1
            if end < len(lines) and HEADER.match(lines[end][1]):
                continue
            break
        item = HEADER.match(row)
        if not item or item[1].lower() in fields:
            break
        key, text = item[1].lower(), item[2]
        end += 1
        if not text and end < len(lines) and not HEADER.match(lines[end][1]):
            text = lines[end][1]
            end += 1
        fields[key] = text
        # A long recipient list can wrap across lines or pages, hiding Date.
        # Only skip address rows if a further header confirms the boundary.
        if pdf and key in {"to", "cc", "bcc"}:
            j = end
            while j < min(i + 16, len(lines)):
                continuation = lines[j][1]
                if (
                    len(continuation) > 1024
                    or HEADER.match(continuation)
                    or not re.search(r"\S+@\S+", continuation)
                ):
                    break
                j += 1
            if j < len(lines) and (following := HEADER.match(lines[j][1])):
                if following[1].lower() in {"to", "cc", "bcc", "sent", "date", "subject"}:
                    end = j
    if "from" in fields and (len(fields) > 1 or i == 0):
        if title:
            fields.setdefault("subject", title[2])
            fields["reference"] = title[1]
            if end < len(lines) and (route := ROUTING.fullmatch(lines[end][1])):
                fields["branch"] = route[2].strip()
                fields["reply_to"] = route[1]
                end += 1
                if end < len(lines) and lines[end][1].lower().startswith("attachments:"):
                    end += 1
        return end, fields
    if i == 0 and set(fields).intersection({"date", "sent"}) and len(fields) > 1:
        return end, fields
    return None


def read_thread(kind: str, data: bytes) -> Thread:
    if not data or len(data) > MAX_BYTES:
        raise IntakeError("Use a nonempty file up to 12 MiB.")
    if kind == "pdf":
        pages = _pdf(data)
    elif kind == "eml":
        pages = [_eml(data)]
    elif kind == "text":
        try:
            pages = [data.decode("utf-8-sig")]
        except UnicodeDecodeError:
            raise IntakeError("Paste readable email text.") from None
    else:
        raise IntakeError("Choose PDF or EML, or paste the conversation.")
    if sum(map(len, pages)) > MAX_CHARS:
        raise IntakeError("The text is too long. Choose a shorter thread.")
    if kind == "pdf":
        source, subject, notes = _print_lines(pages)
    else:
        source = [(1, row.strip()) for row in pages[0].replace("\xa0", " ").splitlines()]
        subject = ""
        notes = []
    lines = [(n, re.sub(r"^(?:\s*>\s*)+", "", line)) for n, line in source]
    messages = []
    seen = set()
    fields = {}
    start = 0
    body = []

    def finish(end: int):
        nonlocal body
        text = "\n".join(body).strip()
        body = []
        if not text:
            return
        sender = fields.get("from") or None
        if sender and sender.startswith('"') and sender.endswith('"') and "@" not in sender:
            sender = sender[1:-1] or None
        date = fields.get("date") or fields.get("sent") or None
        key = (sender, date, " ".join(text.split()), fields.get("reference"))
        if sender and date and key in seen:
            notes.append("Repeated quoted messages were collapsed.")
            return
        seen.add(key)
        refs = sorted({n for n, row in lines[start:end] if row}) if kind == "pdf" else []
        printed = None
        if "reference" in fields:
            printed = PrintedHeader(
                reference=fields["reference"],
                subject=fields["subject"],
                branch=fields.get("branch"),
                reply_to=fields.get("reply_to"),
            )
        messages.append(
            Message(id="", sender=sender, date=date, body=text, pages=refs, printed=printed)
        )

    i = 0
    while i < len(lines):
        found = _start(lines, i, pdf=kind == "pdf")
        if found:
            finish(i)
            start = i
            i, fields = found
            subject = subject or fields.get("subject", "")
            continue
        row = lines[i][1]
        if not DIVIDER.match(row) and (row or (body and body[-1])):
            body.append(row)
        i += 1
    finish(i)
    if not messages:
        raise IntakeError("No message body found. Paste the expanded conversation.")
    if len(messages) > MAX_MESSAGES:
        raise IntakeError("Too many messages. Choose a shorter conversation.")
    if len(messages) == 1:
        notes.append("Only one message found. Check that earlier replies are visible.")
    if any(not m.sender for m in messages):
        notes.append("Some senders are unknown. Check the original headers.")
    dates = [_time(m.date) for m in messages]
    if None in dates or len({d[:2] for d in dates if d}) != 1:
        notes.append("Dates are missing or ambiguous. Source order was preserved.")
    else:
        if not dates[0][0]:
            notes.append("No year provided. Check the order if the thread crosses New Year.")
        messages = [
            m for _, m in sorted(zip(dates, messages, strict=True), key=lambda pair: pair[0][2])
        ]
    for i, message in enumerate(messages, 1):
        message.id = f"M{i}"
    return Thread(
        subject=subject or "Email thread", messages=messages, warnings=list(dict.fromkeys(notes))
    )
