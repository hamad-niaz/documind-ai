import json
from pathlib import Path

import faiss

from app.chunking import chunk_records, clean_text
from app.embeddings import embed_texts
from app.ingestion import load_folder

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "docs"
QUESTIONS_FILE = ROOT / "eval" / "test_questions.json"
RESULTS_FILE = ROOT / "eval" / "results.json"

CONFIGS = [(400, 60), (600, 100), (800, 120)]
K_MAX = 5


def check_keywords(records, questions):
    full_text = " ".join(clean_text(r["text"]).lower() for r in records)
    missing = [q for q in questions if q["keyword"].lower() not in full_text]
    if missing:
        print("WARNING: keyword document mein nahi mila:")
        for q in missing:
            print(f"  - '{q['keyword']}'  ({q['question'][:60]}...)")
        print()
    return len(missing)


def evaluate(records, questions, chunk_size, overlap):
    chunks = chunk_records(records, chunk_size, overlap)
    vectors = embed_texts([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    q_vecs = embed_texts([q["question"] for q in questions])
    _, ids = index.search(q_vecs, K_MAX)

    ranks, misses = [], []
    for q, row in zip(questions, ids):
        rank = None
        for pos, i in enumerate(row, start=1):
            c = chunks[i]
            if c["source"] == q["source"] and q["keyword"].lower() in c["text"].lower():
                rank = pos
                break
        ranks.append(rank)
        if rank is None:
            misses.append(q["question"])

    n = len(ranks)

    def hit(k):
        return sum(1 for r in ranks if r and r <= k) / n

    mrr = sum(1 / r for r in ranks if r) / n
    return {
        "chunk_size": chunk_size,
        "overlap": overlap,
        "num_chunks": len(chunks),
        "hit@1": round(hit(1), 3),
        "hit@3": round(hit(3), 3),
        "hit@5": round(hit(5), 3),
        "mrr": round(mrr, 3),
        "misses": misses,
    }


if __name__ == "__main__":
    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    records = load_folder(DOCS_DIR)
    print(f"{len(questions)} questions, {len(records)} page records\n")

    check_keywords(records, questions)

    results = []
    for size, overlap in CONFIGS:
        res = evaluate(records, questions, size, overlap)
        results.append(res)
        print(
            f"size={size:<4} overlap={overlap:<4} chunks={res['num_chunks']:<5} "
            f"Hit@1={res['hit@1']}  Hit@3={res['hit@3']}  Hit@5={res['hit@5']}  MRR={res['mrr']}"
        )

    RESULTS_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")

    best = max(results, key=lambda r: r["mrr"])
    print(f"\nBest config by MRR: size={best['chunk_size']}, overlap={best['overlap']}")
    print("Missed questions for best config:")
    for m in best["misses"]:
        print(" -", m)