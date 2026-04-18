from pathlib import Path
from uuid import uuid4

UPLOAD_DIR = Path("storage/uploads")


def ensure_storage_dir():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(original_name: str) -> str:
    ext = Path(original_name).suffix
    return f"{uuid4().hex}{ext}"