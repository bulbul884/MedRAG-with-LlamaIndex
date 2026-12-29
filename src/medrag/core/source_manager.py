from pathlib import Path
from uuid import uuid4


PDF_DIR = Path("data/raw")


def save_pdf(filename: str, content: bytes) -> Path:
    """Save an uploaded clinical guideline PDF."""

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    if not content:
        raise ValueError("Uploaded PDF is empty.")

    if not content.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file.")

    PDF_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = Path(filename).name
    file_path = PDF_DIR / f"{uuid4().hex[:8]}_{safe_name}"

    file_path.write_bytes(content)

    return file_path


def list_pdfs() -> list[Path]:
    """Return all available PDF files."""

    PDF_DIR.mkdir(parents=True, exist_ok=True)

    return sorted(PDF_DIR.glob("*.pdf"))


def delete_pdf(filename: str) -> bool:
    """Delete a PDF using its stored filename."""

    safe_name = Path(filename).name
    file_path = PDF_DIR / safe_name

    if not file_path.exists() or file_path.suffix.lower() != ".pdf":
        return False

    file_path.unlink()

    return True
