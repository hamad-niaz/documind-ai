from pathlib import Path

from docx import Document
from pypdf import PdfReader

SUPPORTED = {".pdf", ".txt", ".docx"}


def load_txt(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [{"text": text, "source": path.name, "page": 1}]


def load_pdf(path: Path) -> list[dict]:
    reader = PdfReader(str(path))
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append({"text": text, "source": path.name, "page": number})
    return pages


def load_docx(path: Path) -> list[dict]:
    # DOCX mein fixed page numbers nahi hote, isliye page 1 rakha hai
    doc = Document(str(path))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [{"text": text, "source": path.name, "page": 1}]


def load_document(path: Path) -> list[dict]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return load_pdf(path)
    if ext == ".txt":
        return load_txt(path)
    if ext == ".docx":
        return load_docx(path)
    raise ValueError(f"Unsupported file type: {ext}")


def load_folder(folder: Path) -> list[dict]:
    records = []
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in SUPPORTED:
            try:
                records.extend(load_document(path))
            except Exception as e:
                print(f"Skipping {path.name}: {e}")
    return records


if __name__ == "__main__":
    docs_dir = Path(__file__).resolve().parent.parent / "data" / "docs"
    records = load_folder(docs_dir)
    print(f"Total records: {len(records)}")
    for r in records[:5]:
        print(f"{r['source']} | page {r['page']} | {len(r['text'])} chars")
        print(r["text"][:150].replace("\n", " "), "\n")