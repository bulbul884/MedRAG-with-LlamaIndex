from pathlib import Path
import pymupdf as fitz


def extract_pages_from_pdf(pdf_path: str | Path) -> list[dict]:
    """Extract text from each PDF page with page numbers."""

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
                    "text": page_text,
                })

    return pages


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extract text from all pages of a PDF file."""

    pages = extract_pages_from_pdf(pdf_path)

    return "\n".join(page["text"] for page in pages)