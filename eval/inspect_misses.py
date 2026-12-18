import json
from pathlib import Path

import faiss

from app.chunking import chunk_records
from app.embeddings import embed_texts
from app.ingestion import load_folder

ROOT = Path(__file__).resolve().parent.parent
questions = json.loads((ROOT / "eval" / "test_questions.json").read_text(encoding="utf-8"))
records = load_folder(ROOT / "data" / "docs")

chunks = chunk_records(records, 400, 60)
vectors = embed_texts([c["text"] for c in chunks])
index = faiss.IndexFlatIP(vectors.shape[1])
index.add(vectors)

MISSED = ["2048", "sine and cosine", "restricted attention"]

for q in questions:
    if q["keyword"] not in MISSED:
        continue
    kw = q["keyword"].lower()
    print(f"\nQ: {q['question']}")
    pages = sorted({c["page"] for c in chunks if kw in c["text"].lower()})
    print(f"   keyword '{q['keyword']}' is on pages: {pages}")
    _, ids = index.search(embed_texts([q["question"]]), 3)
    for i in ids[0]:
        c = chunks[i]
        print(f"   got: page {c['page']} | {c['text'][:90]}")