import sys
from pathlib import Path

from app.ingestion import load_folder

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "docs"
keyword = " ".join(sys.argv[1:]).lower()

for r in load_folder(DOCS_DIR):
    if keyword in r["text"].lower():
        print(r["source"], "| page", r["page"])