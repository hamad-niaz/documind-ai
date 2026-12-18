import re
from pathlib import Path

from app.ingestion import load_folder


def clean_text(text: str) -> str:
    text = text.replace("\r", "")
    text = re.sub(r"-\n(\w)", r"\1", text)           # line break par kate hue words jodo
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)     # single newline ko space banao
    text = re.sub(r"[ \t]+", " ", text)              # extra spaces hatao
    text = re.sub(r"\n{3,}", "\n\n", text)           # bahut saari khali lines hatao
    return text.strip()


def split_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            # sentence ya paragraph ke end par todne ki koshish karo
            window = text[start:end]
            cut = max(window.rfind(". "), window.rfind("? "),
                      window.rfind("! "), window.rfind("\n"))
            if cut > chunk_size * 0.5:
                end = start + cut + 1
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= n:
            break
        next_start = end - overlap
        if next_start > start:
            # agar word ke beech mein hain, to agle word ki shuruaat tak aage badho
            if text[next_start - 1] != " ":
                space = text.find(" ", next_start)
                if space != -1 and space < end:
                    next_start = space + 1
            start = next_start
        else:
            start = end
    return chunks


def chunk_records(records: list[dict], chunk_size: int = 600, overlap: int = 100) -> list[dict]:
    chunks = []
    for rec in records:
        text = clean_text(rec["text"])
        for i, piece in enumerate(split_text(text, chunk_size, overlap)):
            chunks.append({
                "chunk_id": f"{rec['source']}::p{rec['page']}::c{i}",
                "text": piece,
                "source": rec["source"],
                "page": rec["page"],
            })
    return chunks


if __name__ == "__main__":
    docs_dir = Path(__file__).resolve().parent.parent / "data" / "docs"
    records = load_folder(docs_dir)

    for size, overlap in [(400, 60), (600, 100), (800, 120)]:
        chunks = chunk_records(records, size, overlap)
        avg = sum(len(c["text"]) for c in chunks) / len(chunks)
        print(f"size={size}, overlap={overlap} -> {len(chunks)} chunks, avg {avg:.0f} chars")

    sample = chunk_records(records, 600, 100)[3]
    print("\nSample chunk:")
    print(sample["chunk_id"])
    print(sample["text"])
    