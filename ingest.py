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


def ingest():
    # 1) Gather every chunk across all documents first.
    items = []  # each: (record_id, filename, chunk_text)
    for filename, text in load_documents(config.CORPUS_DIR):
        for i, chunk in enumerate(chunk_text(text)):
            record_id = f"{config.CORPUS_NAME}:{filename}:{i}"
            items.append((record_id, filename, chunk))
    if not items:
        print(f"No documents found in {config.CORPUS_DIR}")
        return

    # 2) Embed the whole corpus in one call (batched internally) — one request
    #    for a small corpus keeps us under Voyage's free-tier rate limit.
    vectors = embed_documents([chunk for (_id, _fn, chunk) in items])

    # 3) Pair each chunk with its vector and store.
    records = [
        (record_id, vector, {"corpus": config.CORPUS_NAME, "source": filename, "content": chunk})
        for (record_id, filename, chunk), vector in zip(items, vectors)
    ]
    db.upsert(records)
    print(f"Ingested {len(records)} chunks from corpus '{config.CORPUS_NAME}'.")


if __name__ == "__main__":
    ingest()
