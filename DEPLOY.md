# Deploying the RAG Assistant

The app is a Python (FastAPI) server that serves both the chat page and the `/ask`
API, so it needs a host that runs Python. We use **Render** (free tier). Your Supabase
data already lives in the cloud, so the deployed app just connects to it — no re-ingest
needed.

Your `.env` is gitignored and never leaves your machine. On Render, the same three keys
are set as environment variables.

## 1. Put the code on GitHub (public repo)
From this folder:
```bash
cd /Users/caydenmudd/Desktop/Cayden-2/projects/rag-assistant
git init
git add -A
git status          # CONFIRM .env is NOT listed here
git commit -m "RAG assistant: corpus- and brand-agnostic knowledge assistant"
```
Then create a new **public** repo on github.com (name it e.g. `rag-assistant`, do not
add a README/gitignore — the repo already has them), and push:
```bash
git branch -M main
git remote add origin https://github.com/cmudd-maker11/rag-assistant.git
git push -u origin main
```

## 2. Deploy on Render
1. Go to render.com, sign in (GitHub login is easiest), and authorize Render to see the repo.
2. **New +  ->  Blueprint  ->** pick the `rag-assistant` repo. Render reads `render.yaml`.
3. It will prompt for three secret values — paste the same ones from your `.env`:
   - `ANTHROPIC_API_KEY`
   - `VOYAGE_API_KEY`
   - `SUPABASE_DB_URL`
4. Click **Apply / Deploy**. First build takes a few minutes.
5. When it's live, Render gives you a URL like `https://rag-assistant.onrender.com`.

## 3. Remove the Voyage rate cap (so visitors don't get throttled)
Add a payment method at dashboard.voyageai.com. You still get 200M free tokens for
voyage-3, so this stays free — it just lifts the 3-requests-per-minute limit that would
otherwise throttle a public demo.

## Notes
- **Free tier sleeps.** After ~15 min idle the app spins down; the next visit takes
  ~30-60s to wake, then it's fast. Fine for a portfolio link.
- **Updating the site.** Push to `main` and Render redeploys automatically.
- **Changing the demo corpus or brand.** Edit `config.py` (corpus) or `web/brand.js`
  (brand), commit, and push. For a new corpus you also re-run `ingest.py` locally once
  (it writes to the shared Supabase the live app reads).
