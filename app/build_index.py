from pathlib import Path

from app.ingestion import load_folder
from app.chunking import chunk_records
from app.vector_store import build_index

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "docs"


def rebuild_index(chunk_size: int = 400, overlap: int = 60) -> int:
    records = load_folder(DOCS_DIR)
    chunks = chunk_records(records, chunk_size, overlap)
    build_index(chunks)
    return len(chunks)


if __name__ == "__main__":
    print(f"{rebuild_index()} chunks indexed")