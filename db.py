"""Store and search vectors in Supabase using the vecs client (pgvector under
the hood). vecs creates and manages the table for us, so there's no SQL to write.
Each record is (id, vector, metadata); we keep the chunk's text and its source
file in the metadata so we can show them with the answer."""
import vecs
import config


def _collection():
    vx = vecs.create_client(config.SUPABASE_DB_URL)
    return vx.get_or_create_collection(
        name=config.COLLECTION_NAME, dimension=config.EMBED_DIM
    )


def upsert(records):
    """records: list of (id, vector, metadata). Re-running with the same ids
    replaces those rows instead of duplicating them."""
    col = _collection()
    col.upsert(records=records)
    col.create_index()  # builds/refreshes the similarity-search index


def search(query_vector, corpus, k):
    """Return [(metadata, similarity), ...] for the k nearest chunks in this corpus,
    nearest first. similarity is 1 - cosine_distance (higher = more similar)."""
    col = _collection()
    results = col.query(
        data=query_vector,
        limit=k,
        filters={"corpus": {"$eq": corpus}},
        measure="cosine_distance",
        include_value=True,
        include_metadata=True,
    )
    # each result is (id, distance, metadata)
    return [(metadata, 1 - distance) for (_id, distance, metadata) in results]
