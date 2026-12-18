from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.build_index import DOCS_DIR, rebuild_index
from app.ingestion import SUPPORTED
from app.rag import answer_question
from app.vector_store import INDEX_FILE

app = FastAPI(title="DocMind API")


class Question(BaseModel):
    question: str
    k: int = 4


@app.get("/health")
def health():
    return {"status": "ok", "index_ready": INDEX_FILE.exists()}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    name = Path(file.filename).name
    if Path(name).suffix.lower() not in SUPPORTED:
        raise HTTPException(400, "Only PDF, TXT and DOCX files are supported")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / name).write_bytes(await file.read())
    count = rebuild_index()
    return {"filename": name, "total_chunks": count}


@app.post("/ask")
def ask(body: Question):
    if not INDEX_FILE.exists():
        raise HTTPException(400, "No index found. Upload a document first.")
    if not body.question.strip():
        raise HTTPException(400, "Question is empty")
    return answer_question(body.question, k=body.k)
@app.get("/documents")
def documents():
    files = sorted(
        p.name for p in DOCS_DIR.glob("*") if p.suffix.lower() in SUPPORTED
    )
    return {"documents": files}