"""Read text files from one approved directory only."""
from pathlib import Path

BASE_DIR = (Path(__file__).resolve().parent.parent / "sample_files").resolve()
ALLOWED_SUFFIXES = {".txt", ".md"}
MAX_BYTES = 50_000


def read_text_file(filename: str) -> str:
    path = (BASE_DIR / filename).resolve()  # collapses ".." and symlinks
    if not path.is_relative_to(BASE_DIR):
        raise ValueError("Access denied: path is outside the approved directory.")
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("Only .txt and .md files can be read.")
    if not path.is_file():
        available = sorted(p.name for p in BASE_DIR.iterdir() if p.is_file())
        raise ValueError(f"File not found. Available files: {available}")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("File is too large.")
    return path.read_text(encoding="utf-8")
