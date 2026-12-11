from dataclasses import dataclass
from pathlib import Path
import re
from textwrap import dedent

from pypdf import PdfReader
from pypdf.errors import PyPdfError

EDITION = Path(__file__).with_name("data") / "song-celestial.txt"
CHAPTER = re.compile(r"^[ \t]*CHAPTER ([IVX]+)[ \t]*$", re.MULTILINE)
CLOSING = re.compile(r"^[ \t]*HERE END(?:ETH|S)\b", re.MULTILINE | re.IGNORECASE)
MAX_PDF_SIZE = 16 * 1024 * 1024
MAX_PDF_PAGES = 350
MAX_PDF_TEXT = 1_000_000


class DocumentError(ValueError):
    """A document cannot be indexed."""


@dataclass(frozen=True)
class Section:
    number: int
    label: str
    text: str


@dataclass(frozen=True)
class Document:
    title: str
    sections: list[Section]
    is_gita: bool


def open_edition():
    text = EDITION.read_text(encoding="utf-8-sig")
    chapters = list(CHAPTER.finditer(text))
    if len(chapters) != 18:
        raise DocumentError("The bundled edition must contain 18 chapters.")
    sections = []
    for number, chapter in enumerate(chapters, start=1):
        end = chapters[number].start() if number < len(chapters) else len(text)
        body = CLOSING.split(text[chapter.end():end], maxsplit=1)[0]
        sections.append(Section(number, f"Chapter {chapter[1]}", dedent(body).strip()))
    return Document("Bhagavad Gita", sections, True)


def open_pdf(path):
    if path.stat().st_size > MAX_PDF_SIZE:
        raise DocumentError("Choose a PDF no larger than 16 MiB.")
    sections = []
    total_characters = 0
    try:
        with path.open("rb") as stream:
            pdf = PdfReader(stream)
            if pdf.is_encrypted:
                raise DocumentError("The PDF is password protected.")
            if len(pdf.pages) > MAX_PDF_PAGES:
                raise DocumentError(f"Choose a PDF with at most {MAX_PDF_PAGES} pages.")
            for number, page in enumerate(pdf.pages, start=1):
                text = (page.extract_text() or "").strip()
                total_characters += len(text)
                if total_characters > MAX_PDF_TEXT:
                    raise DocumentError("The PDF contains too much text to index in one session.")
                if text:
                    sections.append(Section(number, f"Page {number}", text))
    except PyPdfError as error:
        raise DocumentError("The PDF could not be read.") from error
    if not sections:
        raise DocumentError("The PDF has no selectable text. Apply OCR before searching it.")
    return Document(path.stem, sections, False)
