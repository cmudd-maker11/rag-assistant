"""All the knobs live here. To point the assistant at a different set of documents,
change CORPUS_NAME and CORPUS_DIR, then re-run ingest.py."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")  # only this project's .env, never one up the tree

# --- The corpus registry: one deployment serves every client here ---
# Each chunk is stored with its corpus label and retrieval filters on it, so two
# clients' documents can share one database without ever seeing each other.
# Adding a client is one line plus a directory.
_HERE = Path(__file__).parent
# Client corpora live in the PRIVATE OS repo beside this one, never in this public
# repo. The server never reads these files; only ingest.py does, and only locally.
# A fresh clone of this repo simply has no client corpora, which is correct.
_CLIENTS = _HERE.parent / "fratello-group" / "clients"
CORPORA = {
    "sample-business": _HERE / "sample-corpus",
    "tesla-electric": _CLIENTS / "tesla-electric" / "assistant-corpus",
}
DEFAULT_CORPUS = "sample-business"

# Per-client answering rules, appended to the shared system prompt for that corpus
# only. This is where a client's guardrails live, so one client's rules can never
# reach another's assistant.
CORPUS_RULES = {
    "tesla-electric": (
        "When someone asks what a job costs, how much something is, or what you charge, "
        "the documents DO answer that question: the answer is that Goran prices each job "
        "after he sees what is involved. Give that answer and the phone number. Do not use "
        "the not-in-the-documents reply for a cost question. "
        "Do NOT cite source file names and do NOT put any file name in parentheses. "
        "This assistant talks to customers on a public website, where a file name like "
        "(faq.md) reads as a broken page. Override the citation instruction above and "
        "write plain prose with no sources. "
        "Never state, estimate or guess a dollar figure for any job. "
        "Never book, schedule or promise a time. Hand that off to a call or a text."
    ),
}

# Browsers on these sites may call /ask. Anything else gets no CORS grant.
ALLOWED_ORIGINS = [
    "https://teslaelectricllc.com",
    "https://www.teslaelectricllc.com",
    "https://tesla-electric-f1b9.netlify.app",
    "http://localhost:8778",
    "http://localhost:8000",
]

# Back-compat: the single-corpus knob still works for ingest and local runs.
CORPUS_NAME = DEFAULT_CORPUS
CORPUS_DIR = CORPORA[DEFAULT_CORPUS]

# --- Models ---
ANSWER_MODEL = "claude-haiku-4-5"               # swap to claude-sonnet-5 / claude-opus-5 if needed
EMBED_MODEL = "voyage-3.5"
EMBED_DIM = 1024                                 # voyage-3.5 default output dimension

# --- Retrieval ---
COLLECTION_NAME = "knowledge"                    # the vecs collection (table) name
TOP_K = 4                                        # how many chunks to retrieve per question
MIN_SIMILARITY = 0.4                             # below this, treat as "not in the docs"

# --- Secrets (from .env) ---
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
VOYAGE_API_KEY = os.environ.get("VOYAGE_API_KEY")


def pin_driver(url):
    """Name the Postgres driver explicitly.

    SQLAlchemy 2.1 made psycopg (v3) the default for a bare postgresql:// URL.
    vecs cannot run on v3: it sends "SET LOCAL ivfflat.probes = :probes" as a
    bound parameter and Postgres rejects bind params in SET. Leaving the driver
    to SQLAlchemy's default is what broke the live demo on 2026-12-01.
    """
    if not url:
        return url
    for prefix in ("postgresql+psycopg2://", "postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg2://" + url[len(prefix):]
    return url


SUPABASE_DB_URL = pin_driver(os.environ.get("SUPABASE_DB_URL"))
