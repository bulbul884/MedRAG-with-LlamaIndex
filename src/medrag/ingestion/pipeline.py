from pathlib import Path

from medrag.ingestion.chunker import split_text_into_chunks
from medrag.ingestion.pdf_reader import extract_text_from_pdf


def process_pdf(
    pdf_path: str | Path,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Extract text from a PDF and split it into chunks."""

    extracted_text = extract_text_from_pdf(pdf_path)

    chunks = split_text_into_chunks(
        extracted_text,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    return chunks
