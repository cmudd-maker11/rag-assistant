# RAG Assistant

A corpus-agnostic retrieval-augmented-generation assistant. Point it at a folder of
documents and it answers questions about them in a web chat, cites its sources, and
says "I don't have that in the documents" when the answer isn't there.

See `GLOSSARY.md` for plain-language definitions of every concept.

## How it works
- **Ingest (once per corpus):** load docs -> chunk -> embed with Voyage -> store in Supabase.
- **Ask (per question):** embed the question -> find the nearest chunks in Supabase -> Claude writes a grounded, cited answer.

## Setup
1. `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
2. Create accounts and keys: Anthropic, Voyage AI, Supabase (enable the `vector` extension).
3. `cp .env.example .env` and fill in the three values.
4. `.venv/bin/python ingest.py`
5. `.venv/bin/python -m uvicorn server:app --reload` then open http://127.0.0.1:8000

## Point it at a different set of documents
1. Put the documents in a folder.
2. In `config.py`, set `CORPUS_NAME` and `CORPUS_DIR` to that folder.
3. Re-run `ingest.py`. That's it — no code changes.

## Tech
Python, Voyage AI (embeddings), Supabase/pgvector via vecs (vector storage + search),
Claude (answers), FastAPI (server). Plain HTML/JS chat page, no build step.
