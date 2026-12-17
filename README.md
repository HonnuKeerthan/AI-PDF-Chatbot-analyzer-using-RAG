# PageProof: AI PDF Chatbot (RAG)

Upload PDFs, ask questions, get answers with page references.

## Setup (MacBook Air M1)
    brew install python@3.12
    cd ai-pdf-chatbot
    python3.12 -m venv .venv && source .venv/bin/activate
    pip install -r backend/requirements.txt
    cp .env.example .env      # add a free key from console.groq.com
    cd backend && uvicorn main:app --reload
Open http://127.0.0.1:8000. The first run downloads the embedding model.

## Architecture
```mermaid
flowchart LR
  B[Browser] --> A[FastAPI] --> S[(SQLite)]
  A --> P[PyMuPDF] --> C[Chunks] --> E[MiniLM embeddings] --> V[(Chroma)]
  A --> Q[Question] --> V --> R[Relevant chunks] --> L[Groq LLM] --> B
```

## Concepts
| Term | Meaning | Why, and where | Everyday example |
|---|---|---|---|
| Chunking | Cutting text into small overlapping pieces | Search stays precise (pdf_processor.py) | Index cards |
| Embedding | Numbers representing meaning | "salary" matches "pay" (vector_store.py) | Map coordinates |
| Vector database | Stores embeddings, finds nearest | Fast search (Chroma) | Shelving similar books together |
| Retrieval | Picking the closest chunks | Only useful text goes to the LLM | Finding the right pages |
| RAG | Retrieve, then generate | Grounded answers (rag.py) | Open-book exam |

## Test checklist
1. Register, log in, upload two text PDFs.
2. Ask a fact and check the cited page.
3. Ask a follow-up ("explain that more").
4. Ask something unrelated: it should say the information is unavailable.
5. Upload a scanned PDF: it should mention OCR.
6. Log in as another user: no documents should show.

## GitHub and deployment
    git init && git add . && git commit -m "PDF chatbot"
    git remote add origin <your-repo-url> && git push -u origin HEAD
To deploy, use a host with a persistent disk. Set GROQ_API_KEY there, run from `backend`
with `uvicorn main:app --host 0.0.0.0 --port $PORT`, use HTTPS, and add `secure=True`
to the cookie. The embedding model needs a fair amount of RAM, so very small free tiers may fail.

## Limits
One chat thread per user, no OCR, no login rate limiting. Source tags list retrieved pages.

## Resume description
Built a multi-user RAG web app (FastAPI, LangChain, Chroma, SQLite) that answers
questions over PDFs with page citations, relevance filtering and hashed-password login.

## project demo
https://www.youtube.com/watch?v=B2iRuCnULLs


