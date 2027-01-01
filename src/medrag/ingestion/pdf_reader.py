from pathlib import Path
import re
import pymupdf as fitz


def extract_printed_page_number(page_text: str) -> str:
    """Extract the printed page number from the last non-empty text line."""

    lines = [line.strip() for line in page_text.splitlines() if line.strip()]

    if not lines:
        return ""

    last_line = lines[-1]

    if re.fullmatch(r"\d+|[ivxlcdm]+", last_line, re.IGNORECASE):
        return last_line

    return ""


def extract_pages_from_pdf(pdf_path: str | Path) -> list[dict]:
    """Extract text, physical page number and printed page number."""

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    pages = []

    with fitz.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text().strip()

            if page_text:
                pages.append({
                    "page_number": page_number,
                    "printed_page_number": extract_printed_page_number(page_text),
                    "text": page_text,
                })

    return pages


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extract text from all pages of a PDF file."""

    pages = extract_pages_from_pdf(pdf_path)

    return "\n".join(page["text"] for page in pages)
