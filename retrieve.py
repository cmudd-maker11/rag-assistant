"""Phase 2 (retrieval only): a question -> the nearest relevant chunks.
Kept separate from the Claude call so retrieval can be checked on its own.
Chunks below the similarity floor are dropped — that's what lets us honestly
say 'not in the documents' instead of feeding Claude irrelevant text."""
import config
import db
from embeddings import embed_query


def retrieve(question, k=None, corpus=None):
    k = k or config.TOP_K
    corpus = corpus or config.DEFAULT_CORPUS
    query_vector = embed_query(question)
    hits = db.search(query_vector, corpus=corpus, k=k)
    return [
        {"source": metadata["source"], "content": metadata["content"], "score": score}
        for (metadata, score) in hits
        if score >= config.MIN_SIMILARITY
    ]
