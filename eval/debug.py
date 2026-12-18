import json
from pathlib import Path

import faiss

from app.chunking import chunk_records
from app.embeddings import embed_texts
from app.ingestion import load_folder

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "docs"
QUESTIONS_FILE = ROOT / "eval" / "test_questions.json"

records = load_folder(DOCS_DIR)
print("Files found in data/docs:")
for name in sorted({r["source"] for r in records}):
    pages = [r["page"] for r in records if r["source"] == name]
    print(f" - {name} (pages 1 to {max(pages)})")

chunks = chunk_records(records, 600, 100)
vectors = embed_texts([c["text"] for c in chunks])
index = faiss.IndexFlatIP(vectors.shape[1])
index.add(vectors)

questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
for q in questions:
    print(f"\nQ: {q['question']}")
    print(f"   expected: {q['source']} | page {q['page']}")
    _, ids = index.search(embed_texts([q["question"]]), 3)
    for i in ids[0]:
        c = chunks[i]
        print(f"   got:      {c['source']} | page {c['page']} | {c['text'][:70]}")