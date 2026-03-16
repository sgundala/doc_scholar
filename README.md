# Doc Scholar

Doc Scholar is a document question-answering web app for uploaded PDFs.

It uses:
- `Streamlit` for the UI
- `FastAPI` for the backend API
- hybrid RAG with `BM25` plus semantic search
- `FAISS` for dense retrieval
- local `Ollama` for answer generation
- `LangSmith` for traces

## Architecture

The current app flow is:

1. User uploads one or more PDFs in the Streamlit UI.
2. FastAPI stores the files and metadata.
3. The app extracts text, chunks the document, creates embeddings, and indexes chunks for:
   - lexical search with `BM25`
   - semantic search with `FAISS`
4. At question time, the backend:
   - retrieves candidates with BM25 and dense search
   - fuses results
   - reranks them
   - sends the grounded context to local `Ollama`
5. The answer is returned with citations.

## Important Note On Processing

The current implementation is mostly synchronous at runtime.

There is a worker/task boundary in the code, but package processing is currently triggered through the API and completed in-process when you run `Process package`.

So the correct public description today is:
- `Streamlit UI`
- `FastAPI backend`
- `BM25 + FAISS hybrid RAG`
- `Ollama-exposed local Llama for answer generation`
- `LangSmith tracing`
- `currently synchronous package processing`

If you want a stricter production claim later, we should first convert package ingestion into a true background worker execution path.

## Local Run

Create a virtual environment and install the project:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -e ".[dev]"
```

Start the API:

```bash
.venv/bin/uvicorn book_rag.api.main:create_app --factory --reload
```

Start the UI in another terminal:

```bash
.venv/bin/streamlit run src/book_rag/ui/app.py
```

## Test

```bash
.venv/bin/pytest tests/unit tests/integration -v
```
