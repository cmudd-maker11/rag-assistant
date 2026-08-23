"""Turn text into vectors with Voyage AI. The SAME model must be used for
documents (ingest) and queries (search), or the vectors won't line up — both
functions read the model from config.py. Voyage's input_type flag tells it
whether it's embedding a stored document or a search query, which improves
retrieval quality."""
import time
import voyageai
import config

_client = voyageai.Client()  # reads VOYAGE_API_KEY from the environment

# Free Voyage accounts allow ~3 requests/minute. We send chunks in batches and,
# only if there's more than one batch, pause between them to stay under that limit.
_BATCH_SIZE = 100
_SLEEP_BETWEEN_BATCHES = 21  # seconds; keeps us under 3 requests/minute


def embed_documents(texts):
    """Embed a list of chunk texts (for storage). Returns a list of vectors.
    Batches internally so a whole small corpus is usually a single request."""
    vectors = []
    for start in range(0, len(texts), _BATCH_SIZE):
        batch = texts[start:start + _BATCH_SIZE]
        result = _client.embed(batch, model=config.EMBED_MODEL, input_type="document")
        vectors.extend(result.embeddings)
        if start + _BATCH_SIZE < len(texts):
            time.sleep(_SLEEP_BETWEEN_BATCHES)
    return vectors


def embed_query(text):
    """Embed a single question (for search). Returns one vector."""
    result = _client.embed([text], model=config.EMBED_MODEL, input_type="query")
    return result.embeddings[0]
