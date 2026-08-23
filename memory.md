# RAG Assistant — project memory

_Local status for this project. Source of truth for this work. Global rules live in the repo-root MEMORY.md._

**Status:** Code built + offline-verified (2026-08-21). NOT yet run live — waiting on Cayden's API keys.
**Goal:** Corpus-agnostic RAG assistant. Point it at a folder of docs; it answers questions in a web chat, cites sources, says "I don't have that in the documents" when the answer isn't there. Learning build + Centerstone demo + future portfolio case study #7.

**Design/plan:** spec `docs/superpowers/specs/2026-08-19-rag-assistant-design.md`; plan `docs/superpowers/plans/2026-08-21-rag-assistant.md`.

**Stack:** Python. Voyage AI (`voyageai`, model `voyage-3.5`, 1024-dim) for embeddings; Supabase/pgvector via the `vecs` client for vector storage + search; Claude (`claude-haiku-4-5`) for answers; FastAPI server; plain HTML/JS chat page. `config.py` is the corpus knob (change CORPUS_NAME + CORPUS_DIR, re-run ingest). Two phases: `ingest.py` (once) and `retrieve.py`/`ask.py` (per question).

**Decisions:** answer model Haiku 4.5 to start (swappable in config); first demo corpus = generated fake plumbing business ("Redline Plumbing") in `sample-corpus/`; grounding is a hard rule and the honest fallback returns WITHOUT calling Claude when nothing clears the similarity floor (MIN_SIMILARITY=0.4). Dropped the hand-written schema.sql from the spec in favor of `vecs` (it manages the table).

**Verified offline:** deps install (Python 3.9 venv), all modules import, chunker tests 4/4 pass, integration tests skip cleanly without keys.

**LEFT (Cayden's Task 11):** create accounts + keys (Anthropic, Voyage, Supabase w/ `vector` extension enabled), create `.env` from `.env.example` (ask-first), run `ingest.py`, run `pytest` for real (retrieve + ask should pass), start `uvicorn server:app --reload`, try it at localhost:8000, then prove the corpus swap with `second-corpus/`. **Known watch-point:** confirm the `vecs` query result tuple order is `(id, distance, metadata)` on first live retrieval — fix `db.search` unpacking if not. Not a git repo, nothing committed.

**Next after live:** deploy it (shareable Centerstone demo), add to portfolio as case study #7, then point at a real corpus (The Hope Collective or a Wheaton class).
