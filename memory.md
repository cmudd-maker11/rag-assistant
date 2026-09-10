# RAG Assistant — project memory

_Local status for this project. Source of truth for this work. Global rules live in the repo-root MEMORY.md._

**Status:** LIVE + deployed (2026-08-25). Public demo: https://rag-assistant-viwg.onrender.com — grounded/cited answers working in production. Code public at github.com/cmudd-maker11/rag-assistant. Deployed on Render (free tier) via `render.yaml` blueprint; 3 keys set as Render env vars. Web page restyled to Centerstone brand + added a one-file brand knob (`web/brand.js`) → now white-label (corpus knob = config.py, brand knob = brand.js).

**Deploy gotcha (important for any cloud host):** Supabase **Direct connection** (`db.<ref>.supabase.co:5432`) is **IPv6-only** — works from a Mac, fails on Render/most hosts (IPv4) with "Network is unreachable". Fix = use the **Session pooler** URI (`postgres.<ref>@aws-0-<region>.pooler.supabase.com:5432`, IPv4-friendly). Render runs Python 3.14.

**Free-tier notes:** Render sleeps after ~15 min idle (first hit ~30-60s cold start). Voyage free tier = 3 requests/min until a payment method is added (still free to 200M tokens) — add it before sharing the demo widely so visitors aren't throttled. Ingest batches all chunks into one Voyage request to stay under the cap.
**Goal:** Corpus-agnostic RAG assistant. Point it at a folder of docs; it answers questions in a web chat, cites sources, says "I don't have that in the documents" when the answer isn't there. Learning build + Centerstone demo + future portfolio case study #7.

**Design/plan:** spec `docs/superpowers/specs/2026-08-19-rag-assistant-design.md`; plan `docs/superpowers/plans/2026-08-21-rag-assistant.md`.

**Stack:** Python. Voyage AI (`voyageai`, model `voyage-3.5`, 1024-dim) for embeddings; Supabase/pgvector via the `vecs` client for vector storage + search; Claude (`claude-haiku-4-5`) for answers; FastAPI server; plain HTML/JS chat page. `config.py` is the corpus knob (change CORPUS_NAME + CORPUS_DIR, re-run ingest). Two phases: `ingest.py` (once) and `retrieve.py`/`ask.py` (per question).

**Decisions:** answer model Haiku 4.5 to start (swappable in config); first demo corpus = generated fake plumbing business ("Redline Plumbing") in `sample-corpus/`; grounding is a hard rule and the honest fallback returns WITHOUT calling Claude when nothing clears the similarity floor (MIN_SIMILARITY=0.4). Dropped the hand-written schema.sql from the spec in favor of `vecs` (it manages the table).

**Verified offline:** deps install (Python 3.9 venv), all modules import, chunker tests 4/4 pass, integration tests skip cleanly without keys.

**LEFT (Cayden's Task 11):** create accounts + keys (Anthropic, Voyage, Supabase w/ `vector` extension enabled), create `.env` from `.env.example` (ask-first), run `ingest.py`, run `pytest` for real (retrieve + ask should pass), start `uvicorn server:app --reload`, try it at localhost:8000, then prove the corpus swap with `second-corpus/`. **Known watch-point:** confirm the `vecs` query result tuple order is `(id, distance, metadata)` on first live retrieval — fix `db.search` unpacking if not. Not a git repo, nothing committed.

**Next after live:** deploy it (shareable Centerstone demo), add to portfolio as case study #7, then point at a real corpus (The Hope Collective or a Wheaton class).

**2026-09-08 — demo went down; cause = PAUSED Supabase project, not a deleted one.** Page loaded (GET / = 200) but every question returned 500. Voyage key verified fine on its own (embed_query returns 1024 dims), so the only broken piece was the vector DB.

**Diagnostic trap worth remembering:** a paused Supabase project looks identical to a deleted one from the outside. `db.<ref>.supabase.co` returns NXDOMAIN, `<ref>.supabase.co` does not resolve, and the pooler answers `FATAL: (ENOTFOUND) tenant/user postgres.<ref> not found`. All of that is normal for a pause. Never conclude "deleted" from DNS — check the Supabase dashboard first.

**Fix:** Resume project from the dashboard. Project ref, password, pooler host, and data all survive a pause, so no `.env` change, no Render env change, and no re-ingest. Free projects pause after ~7 days idle and stay resumable for a year (this one until 12 Oct 2027).

**Standing rule:** a demo link backed by a free Supabase project is dead most of the time nobody is using it. Test `/ask` end to end before sharing the link anywhere, and pick sturdier hosting before it goes in a public post.

**2026-09-08 — corpus expanded, prose fix shipped (commit ae43be8).** Demo was thin on WHO and HOW, so visitor questions fell to the fallback. Added `team.md`, `booking.md`, `what-to-expect.md`, `water-heaters.md`, `seasonal.md`, `reviews.md`. Now 15 docs / 30 chunks. Also committed the five corpus files that had never been tracked. Invented company facts to keep consistent: owner Ray Delgado (master plumber, 25 yrs), co-owner Marisol Delgado (office), service mgr Tony Vasquez, water-heater lead Jamie Okafor, 4.8 stars / 340+ reviews / 12,000+ jobs, redlineplumbing.com/schedule, service@redlineplumbing.com.

**`ask.py` SYSTEM prompt hardened.** Two real bugs found by testing production, not by reading code: (1) the model appended an explanatory paragraph AFTER the exact fallback sentence, which defeats the whole demo, fixed by requiring the fallback be the entire reply; (2) answers came back in markdown but `web/app.js` renders with `textContent`, so visitors saw raw `#` and `**`, fixed by requiring plain prose. Also banned em-dashes. Verified live: 0 formatting issues across 9 production questions, fallback exact on 3 off-corpus questions, and "do you do septic pumping" correctly answers "no, we refer out" from `services.md` instead of falling back.

**Deploy note:** corpus changes go live the moment `ingest.py` runs (they live in Supabase); code changes need a git push, which auto-deploys Render in roughly 90 seconds. Two different paths, easy to forget.

**Known retrieval miss (accepted, do not "fix"):** "Are you any good?" scores 0.29 and falls below MIN_SIMILARITY=0.4, so it refuses. Checked 11 short/vague phrasings and every other one passes ("Reviews" 0.549, "Cost?" 0.414, "Who are you?" 0.407, "Are you trustworthy?" 0.405). Slang just does not embed near document language. Lowering the floor to catch it would weaken the honest-fallback guarantee, which is the demo's headline feature. Leaving it.

**2026-09-08 — starter questions + keep-alive shipped (commit 0c8f7d0).** Live and verified in production.

**Starter questions** live in `web/brand.js` as `BRAND.starters`, not in `app.js`, so the white-label promise holds: corpus knob = `config.py`, brand knob = `brand.js`, and starters are corpus-specific so they belong with the brand. Four chips, rendered by `renderStarters()` in `app.js`, removed on first question. All four verified against production. Also changed the visitor-facing fetch error from "Is the server running?" to "Please try again in a moment" — that string sent us chasing the server on 2026-09-08 when the database was the real problem, and it means nothing to a visitor.

**Keep-alive:** `.github/workflows/keep-alive.yml`, cron `0 14 */2 * *` plus `workflow_dispatch`. Asks a real question every two days, which counts as Supabase activity so the project never pauses, and it also asserts the grounded answer AND the fallback, so a broken demo fails the workflow and emails instead of dying silently. Check logic dry-run against production before committing; both assertions passed. **Watch-point:** GitHub disables scheduled workflows on public repos after 60 days with no commits, so if the repo goes quiet, re-enable it in the Actions tab. Confirm the first scheduled run actually fires (next due ~2026-09-10 14:00 UTC) before trusting it.

**Decision: stay on free tier for now.** Supabase Pro ($25/mo) plus Render paid ($7/mo) is not worth it for a portfolio demo. Revisit when this sits in front of a paying Centerstone client or points at a real corpus.

**Deploy timing:** Render auto-deploys on push to `main` and takes roughly 90 seconds, measured twice today.

**2026-09-10 — LinkedIn post went live and the demo went down within minutes (commit 642e707).** Root cause: `db._collection()` called `vecs.create_client()` on EVERY request. Each call builds a new SQLAlchemy engine and pool and nothing disposed them, so connections accumulated until Supabase's session pooler hit its cap and every request 500'd with `FATAL: (EMAXCONNSESSION) max clients reached in session mode - max clients are limited to pool_size: 15`. First request after a restart worked, the second failed.

**Why every test we ran missed it:** each round of testing happened shortly after a redeploy, and a redeploy kills the process and releases the leaked connections. One-at-a-time testing with gaps never accumulated enough to hit 15. **Lesson: for anything that holds a connection, a pass on a handful of spaced-out requests proves nothing. Load test with 25+ sequential requests plus a concurrent burst, against a process that has been running a while.** That is now the standard before calling this demo ready.

**Second trap found while fixing:** `vecs.create_client(url)` accepts only a connection string and calls `create_engine(url)` with SQLAlchemy defaults, which is pool_size 5 + max_overflow 10 = exactly 15. So even ONE correctly-cached client can claim the pooler's entire budget by itself. Fix reaches into `vx.engine` / `vx.Session` after construction to swap in `pool_size=2, max_overflow=1, pool_pre_ping=True, pool_recycle=300`. `pool_pre_ping` also fixes dead connections after Render sleeps. Fragile-ish (touches vecs internals) so re-check it if vecs is ever upgraded.

**Verified after fix:** 43/43 requests passed — 25 sequential, then 8 concurrent, then 10 more sequential. Before the fix it failed on request 2.

**Diagnostic note:** when the pooler is saturated, the local machine cannot connect either, because the leaked connections are held by the Render process. That looks like "the database is down" but it is the app's fault. Redeploying Render frees them.
