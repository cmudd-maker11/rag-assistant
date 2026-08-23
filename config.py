"""All the knobs live here. To point the assistant at a different set of documents,
change CORPUS_NAME and CORPUS_DIR, then re-run ingest.py."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")  # only this project's .env, never one up the tree

# --- The corpus knob: change these two to switch document sets ---
CORPUS_NAME = "sample-business"                 # label stored with every chunk
CORPUS_DIR = Path(__file__).parent / "sample-corpus"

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
SUPABASE_DB_URL = os.environ.get("SUPABASE_DB_URL")
