from pathlib import Path

from medrag.ingestion.chunker import split_text_into_chunks
from medrag.ingestion.pdf_reader import (
    extract_text_from_pdf,
    extract_pages_from_pdf,
)


def process_pdf(
    pdf_path: str | Path,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Extract PDF text and split it into chunks."""

    extracted_text = extract_text_from_pdf(pdf_path)

    return split_text_into_chunks(
        extracted_text,
        chunk_size=chunk_size,
        overlap=overlap,
    )


def process_pdf_with_metadata(
    pdf_path: str | Path,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[dict]:
    """Extract page-wise text and create chunks with page metadata."""

    pages = extract_pages_from_pdf(pdf_path)

    all_chunks = []

    for page in pages:
        chunks = split_text_into_chunks(
            page["text"],
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk in chunks:
            all_chunks.append({
                "text": chunk,
                "page_number": page["page_number"],
                "printed_page_number": page.get("printed_page_number", ""),
            })

    return all_chunks