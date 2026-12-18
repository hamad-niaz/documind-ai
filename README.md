# DocMind: Document Q&A with RAG

![demo](docs/screenshot.png)

<p align="center">
  <img src="data/docs/demo-1.png" width="48%" alt="Answer with citations">
  <img src="data/docs/demo-2.png" width="48%" alt="Source cards with page numbers">
</p>

**Live demo:** LIVE_URL
(The free host puts the app to sleep after some hours of no traffic. If it shows a wake-up button, click it and wait a minute.)

DocMind lets you ask questions about PDF, TXT and DOCX files and get answers with source citations (filename and page). It uses retrieval-augmented generation: relevant text chunks are found with semantic search and passed to an open-source LLM, which is told to answer only from that context.

## Features

- Text extraction from PDF, TXT and DOCX with filename and page metadata
- Text cleaning and overlap-aware chunking
- Sentence embeddings (all-MiniLM-L6-v2) stored in a FAISS index that is saved to disk
- Answers from an open-source LLM (gpt-oss-20b through the Groq API) with inline citations
- "Not found" replies when the answer is not in the documents
- FastAPI backend with upload, ask, documents and health endpoints
- Streamlit chat interface that shows the cited sources and similarity scores
- Evaluation scripts for retrieval (Hit@k, MRR) and for answer quality

## How it works
Documents -> Extraction -> Cleaning and chunking -> Embeddings -> FAISS index                                                       |
Question -> Embedding -> Top-k similar chunks -> LLM -> Answer + citations

## Project structure

app/        ingestion, chunking, embeddings, vector store, LLM call, RAG pipeline
api/        FastAPI backend
frontend/   Streamlit app
eval/       evaluation scripts, test questions and results
data/docs/  documents to index

## Run locally

git clone https://github.com/USERNAME/docmind.git
cd docmind
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

On macOS or Linux, use `source venv/bin/activate` instead of `venv\Scripts\activate`.

Copy `.env.example` to `.env` and add your Groq API key (free at console.groq.com).

Put your documents in `data/docs/`, then build the index and start both servers in two terminals:

python -m app.build_index

uvicorn api.main:app --reload

streamlit run frontend/streamlit_app.py

The public demo runs in a demo mode with a fixed sample document and no upload. Uploading your own files works when you run the project locally.

## Evaluation

Retrieval. 20 questions were written by hand from one document (the "Attention Is All You Need" paper, 15 pages). A retrieved chunk counts as a hit if it contains the answer keyword for that question. Three chunk sizes were compared:

| Chunk size | Overlap | Chunks | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---|---|---|---|---|---|
| 400 | 60 | 144 | 0.70 | 0.85 | 0.85 | 0.775 |
| 600 | 100 | 94 | 0.55 | 0.80 | 0.85 | 0.677 |
| 800 | 120 | 68 | 0.55 | 0.70 | 0.90 | 0.662 |

Chunk size 400 gave the best MRR on this document and question set, so it is the default.

Answer quality.The 20 generated answers were checked by hand against the paper: XX correct, XX partial, XX hallucinated, XX not found.

To reproduce (the test questions expect the paper saved as `data/docs/file_simple.pdf`):

python -m eval.evaluate
python -m eval.answer_eval
python -m eval.label_answers
python -m eval.count_labels

## Limitations

- The evaluation uses one document and 20 questions, so the numbers show a trend and not a general result.
- A hit is keyword based. A chunk can contain the keyword without really answering the question, and an answer split across two chunks counts as a miss.
- Semantic search alone can miss exact terms. For example, a question about the feed-forward layer size retrieved the wrong chunks. Hybrid search (BM25 plus embeddings) would likely help.
- Small chunks retrieve precisely but give the LLM less context per chunk.
- The embedding model is English only, so questions in other languages retrieve worse.
- Scanned PDFs (images) are not supported because there is no OCR.
- The whole index is rebuilt on every upload.
- The public demo has no user accounts, so upload is disabled there.

## Possible next steps

Hybrid search, reranking, OCR for scanned PDFs, a local LLM option through Ollama, and evaluation on more documents.

## Credits

Sample document: Vaswani et al., "Attention Is All You Need" (2017), arxiv.org/abs/1706.03762.

## License

MIT
