import re

from app.llm import generate
from app.vector_store import search

SYSTEM_PROMPT = (
    "You answer questions using only the provided context. "
    "Cite sources inline using plain square brackets like [1] or [2], never any other bracket style. "
    "If the answer is not in the context, say you could not find it in the documents. "
    "Do not make up information."
)


def normalize_citations(text: str) -> str:
    # model kabhi 【1】 jaise brackets use karta hai, unhe [1] bana do
    return re.sub(r"[【\[](\d+)[】\]]", r"[\1]", text)


def build_prompt(question: str, results: list[dict]) -> str:
    blocks = []
    for n, r in enumerate(results, start=1):
        blocks.append(f"[{n}] ({r['source']}, page {r['page']})\n{r['text']}")
    context = "\n\n".join(blocks)
    return f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"


def answer_question(question: str, k: int = 5) -> dict:
    results = search(question, k=k)
    prompt = build_prompt(question, results)
    answer = normalize_citations(generate(prompt, system=SYSTEM_PROMPT))
    sources = [
        {
            "id": n,
            "source": r["source"],
            "page": r["page"],
            "score": round(r["score"], 3),
            "snippet": r["text"][:300],
        }
        for n, r in enumerate(results, start=1)
    ]
    return {"answer": answer, "sources": sources}


if __name__ == "__main__":
    q = input("Question: ")
    out = answer_question(q)
    print("\nAnswer:\n", out["answer"])
    print("\nSources:")
    for s in out["sources"]:
        print(f"[{s['id']}] {s['source']} (page {s['page']}) score={s['score']}")