"""Split raw document text into overlapping word-based chunks.

Small, focused chunks make retrieval accurate: we want to hand Claude the one
paragraph that answers a question, not a whole document. Overlap keeps a sentence
that straddles a boundary from being lost. Pure logic — no API calls."""


def chunk_text(text, chunk_size=200, overlap=40):
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")
    words = text.split()
    if not words:
        return []
    chunks = []
    step = chunk_size - overlap
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + chunk_size]))
        if start + chunk_size >= len(words):
            break
        start += step
    return chunks
