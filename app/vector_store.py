import json
from pathlib import Path

import faiss
import numpy as np

from app.embeddings import embed_texts

INDEX_DIR = Path(__file__).resolve().parent.parent / "data" / "index"
INDEX_FILE = INDEX_DIR / "faiss.index"
META_FILE = INDEX_DIR / "chunks.json"


def build_index(chunks: list[dict]) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectors = embed_texts([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(INDEX_FILE))
    META_FILE.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
    print(f"Index saved: {index.ntotal} vectors")


def load_index():
    index = faiss.read_index(str(INDEX_FILE))
    chunks = json.loads(META_FILE.read_text(encoding="utf-8"))
    return index, chunks


def search(query: str, k: int = 4) -> list[dict]:
    index, chunks = load_index()
    q = embed_texts([query])
    scores, ids = index.search(q, k)
    results = []
    for score, i in zip(scores[0], ids[0]):
        if i == -1:
            continue
        item = dict(chunks[i])
        item["score"] = float(score)
        results.append(item)
    return results