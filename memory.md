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

**2026-09-21 — demo suspended by Render, free instance hours exhausted (not a code bug).** Render emailed "workspace has used all of its 750 free instance hours this month" and suspended BOTH free web services: `rag-assistant` and `ai-missed-call-receptionist`. Verified both URLs return 503. A 664/750 warning email arrived 2026-09-19 and was missed. Services resume automatically on Oct 1; the only way to resume sooner is upgrading to a paid instance.

**The rule that bit us: 750 free instance hours is PER WORKSPACE PER MONTH, not per service.** A month is ~730 hours, so the free budget covers roughly ONE service awake 24/7 across the whole Render account. Two always-warm services burn ~48 hours per calendar day and run out around day 16.

**Cause:** the UptimeRobot 5-minute ping on the receptionist (added 2026-09-10) means that service never sleeps, since Render only sleeps after 15 min of no traffic. Plus `rag-assistant` sits on a public `.onrender.com` URL, which collects bot/scanner traffic on its own and stays awake most of the time. Per-service split not confirmed (that lives on dashboard.render.com/billing behind login), so the attribution is inference from dates, not measured.

**Standing rule: never use a sub-hourly keep-warm ping on Render free.** Keep-warm and hour budget are in direct conflict. A 5-min ping costs ~730 hrs/month and eats the entire workspace allowance by itself; even 30 min costs ~365 hrs/month. Use 60 min or longer if you want the alerting, or drop keep-warm entirely and accept the 30-60s cold start. The GitHub Actions keep-alive every 2 days is the one that actually matters here, since its job is stopping the Supabase pause, not keeping Render warm.

**Decision (2026-09-21): stay free, fix the ping, wait for the Oct 1 reset.** Pay Render Starter ($7/mo) for ONE service only, and only when a real prospect is about to click it. $14/mo for two unpaid portfolio demos does not clear the bar.

**2026-09-21 — follow-up scheduled, and rag-assistant is the suspect.** UptimeRobot (on the receptionist, not this service) is paused, and a GitHub health check now covers the receptionist's alerting. But pausing it only explains ~264 of September's 728 hours. The remaining ~464 belong to THIS service, which never had a keep-warm ping, working out to ~22 hrs/day of something keeping it awake. Best guess is bot and crawler traffic on a public `.onrender.com` URL, unconfirmed because Render only exposes the workspace total, not per-service hours. Supporting evidence: only 29 MB of bandwidth against 728 hours of uptime, so it was awake constantly while serving almost nothing. That is the signature of tiny frequent pings, not visitors.

**If that rate holds, the cap blows again around Oct 23** even with UptimeRobot paused. October budget is ~24 instance hours per DAY across both services combined, ~12 each.

**Scheduled check:** cloud routine `trig_01MbSJ9msy7Fh3AT8THkjT9Z` fires 2026-10-03 13:00 UTC. It runs a real end-to-end check here (`/ask` grounded answer AND the off-corpus fallback), checks Gmail for new Render warnings, and gives Cayden the burn-rate arithmetic to run against the billing page.

**If the burn rate is still too high, the decision is already made:** 750 hours will not stretch across two public demos. Keep the receptionist on Render because it is tied to Centerstone work, and let this one live as a GitHub repo plus the demo video recorded 2026-09-10. Do not pay $14/mo for two unpaid portfolio demos.

**2026-10-08: demo restored after a 17-day outage. Two free tiers took each other down.** The keep-alive had failed 9 straight runs since 2026-09-21 and emailed every 2 days. It was right every time. Two different causes back to back: Sept 21-29 Render was suspended (free instance hours), so runs failed in 7-9 seconds with a 503 `Service Suspended` page. Oct 1 the hours reset and Render came back, but `/ask` then 500'd because Supabase had paused during the outage.

**The coupling lesson, and it is the important one: the keep-alive cannot protect Supabase while Render is down.** The whole job of the GitHub Actions check is to generate database activity every 2 days so the free Supabase project never pauses. It does that by asking the *deployed app* a question. When Render suspended, every request died at the front door and never reached the database, so Supabase hit its ~7-day idle limit and paused anyway, roughly a week into the Render outage. Neither dashboard warns you about this. **A Render suspension silently costs you the database about 7 days later.** If Render ever goes down again for more than a few days, assume Supabase is paused too and check both before debugging anything.

**Restore gotcha: the API gateway comes back BEFORE the pooler tenant registers.** Right after clicking Restore, `<ref>.supabase.co` resolved and the REST API returned 401 (alive, wants a key), but every pooler host still answered `FATAL: (ENOTFOUND) tenant/user postgres.<ref> not found`. That looked identical to a project that had not been resumed at all. It cleared on its own in about 3 minutes. **Do not re-check once and conclude the restore failed, and do not go hunting for a changed connection string.** Poll it for ~5 minutes first. Tried and ruled out along the way: `aws-0` vs `aws-1` pooler hosts, ports 5432 and 6543. Nothing in `.env` had changed.

**Also note `tenant/user not found` fires BEFORE authentication**, so it never means a wrong password. Useful for telling "project not ready" apart from "credentials broken."

**Direct connection is no longer a usable fallback diagnostic from this Mac.** `db.<ref>.supabase.co` is IPv6-only and now has no IPv6 route here, so Python fails with "could not translate host name" even though `host` shows a valid AAAA record. Diagnose through the session pooler only.

**Diagnostic table name:** the vecs collection is `vecs.knowledge` (`COLLECTION_NAME = "knowledge"` in config.py), NOT `vecs.<CORPUS_NAME>`. `select count(*) from vecs.knowledge` should return 30. Guessing `vecs.docs` cost a confusing round trip where a working connection looked like missing data.

**Verified 2026-10-08:** pooler connects, `vecs.knowledge` = 30 rows (data survived the pause, no re-ingest, no `.env` or Render env change). Live `/ask` returns a grounded cited answer ("Do you do estimates?" -> pricing.md, 200 in 75s with cold start) and the off-corpus fallback is exact ("I don't have that in the documents.", 200 in 0.3s). Keep-alive dispatched by hand, run 37815877381 **succeeded** in 4s.

**Still open: the Render hour cap.** The 2026-09-21 note predicted the cap blows again around Oct 23 if the burn rate held, which would restart this exact two-stage failure. One encouraging data point from today: the demo took 52-75 seconds to wake on first hit, meaning it had genuinely been asleep, which argues against the "awake 22 hrs/day from bot traffic" theory. Worth confirming against the billing page before Oct 23 and settling the keep-it-or-archive call then.

**Note: this `memory.md` is tracked in the PUBLIC rag-assistant repo.** No secrets in it (`.env` is gitignored, no project ref, no keys), but the business reasoning and cost decisions are public. Keep the project ref and anything account-specific out of this file.

**2026-11-30 — multi-client: corpus registry, per-client rules, CORS (commit 48024d5, NOT PUSHED).**
Retrieval already filtered by corpus label (`db.search` passes `filters={"corpus": {"$eq": corpus}}`),
so the database was multi-tenant from day one. What was single-tenant was `config.CORPUS_NAME`, a
global. Now: `config.CORPORA` is a slug→directory registry, `/ask` takes an optional `corpus` and
400s on an unregistered one, and `retrieve`/`ask`/`ingest` all take a corpus argument
(`python ingest.py <slug>`). **Ingesting a client does not touch another client's chunks.** The
Redline Plumbing demo is untouched and still the default.

**`config.CORPUS_RULES` is per-client guardrails** appended to the shared SYSTEM prompt for that
corpus only. Tested that one client's rules can never reach another's assistant.

**Why that exists:** the SYSTEM fallback rule is absolute, so "how much does a panel upgrade cost"
returned "I don't have that in the documents" even though `pricing.md` scored 0.489 and was
retrieved first. The model was obeying: there is no dollar figure in the docs. Corpus wording
fixed it for some phrasings and not others ("what do you charge for an EV charger" worked, "how
much to wire a hot tub" did not). **A prompt-level rule was the only reliable fix, and it had to be
per-client so it could not change the Centerstone demo.**

**CORS** is now on, locked to `config.ALLOWED_ORIGINS`. There was none before, so a widget on a
client domain would have been blocked outright.

**Client corpora live in the PRIVATE Cayden-2 repo**, at
`projects/fratello-group/clients/<client>/assistant-corpus/`, never here. This repo is public and
the documents carry a real person's phone, licence number and email. A test asserts no registered
corpus resolves inside this repo. The server never reads corpus files; only `ingest.py` does, and
only locally, so a Render deploy needs none of them.

**Python 3.9 in `.venv`:** `str | None` in a Pydantic model is a runtime TypeError. Use
`Optional[str]`.
