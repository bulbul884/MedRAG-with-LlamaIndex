from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
GUIDELINES_DIR = DATA_DIR / "guidelines"
PROCESSED_DIR = DATA_DIR / "processed"

QDRANT_DB_DIR = PROJECT_ROOT / "qdrant_db"

PROJECT_NAME = "MedRAG"