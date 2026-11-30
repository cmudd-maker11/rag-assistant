"""Phase 1: load documents -> chunk -> embed -> store.
Run this once per corpus, and again whenever the documents change."""
from pathlib import Path
from pypdf import PdfReader
import config
import db
from chunking import chunk_text
from embeddings import embed_documents


def load_documents(corpus_dir):
    """Yield (filename, text) for each .md/.txt/.pdf file in the corpus directory."""
    for path in sorted(Path(corpus_dir).rglob("*")):
        suffix = path.suffix.lower()
        if suffix in (".md", ".txt"):
            yield path.name, path.read_text(encoding="utf-8")
        elif suffix == ".pdf":
            reader = PdfReader(str(path))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            yield path.name, text


def ingest(corpus=None):
    corpus = corpus or config.DEFAULT_CORPUS
    if corpus not in config.CORPORA:
        raise SystemExit(f"Unknown corpus '{corpus}'. Known: {', '.join(config.CORPORA)}")
    corpus_dir = config.CORPORA[corpus]

    # 1) Gather every chunk across all documents first.
    items = []  # each: (record_id, filename, chunk_text)
    for filename, text in load_documents(corpus_dir):
        for i, chunk in enumerate(chunk_text(text)):
            record_id = f"{corpus}:{filename}:{i}"
            items.append((record_id, filename, chunk))
    if not items:
        print(f"No documents found in {corpus_dir}")
        return

    # 2) Embed the whole corpus in one call (batched internally) — one request
    #    for a small corpus keeps us under Voyage's free-tier rate limit.
    vectors = embed_documents([chunk for (_id, _fn, chunk) in items])

    # 3) Pair each chunk with its vector and store.
    records = [
        (record_id, vector, {"corpus": corpus, "source": filename, "content": chunk})
        for (record_id, filename, chunk), vector in zip(items, vectors)
    ]
    db.upsert(records)
    print(f"Ingested {len(records)} chunks from corpus '{corpus}'.")


if __name__ == "__main__":
    import sys
    ingest(sys.argv[1] if len(sys.argv) > 1 else None)
