from pathlib import Path

import pymupdf as fitz


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extract text from all pages of a PDF file."""

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_text = []

    with fitz.open(pdf_path) as pdf:
        for page in pdf:
            page_text = page.get_text()

            if page_text.strip():
                extracted_text.append(page_text)

    return "\n".join(extracted_text)
