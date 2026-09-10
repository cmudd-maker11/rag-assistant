"""Store and search vectors in Supabase using the vecs client (pgvector under
the hood). vecs creates and manages the table for us, so there's no SQL to write.
Each record is (id, vector, metadata); we keep the chunk's text and its source
file in the metadata so we can show them with the answer."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import vecs
import config


# One client for the life of the process. vecs.create_client builds a connection
# pool, so calling it per request leaks connections until Supabase's pooler
# refuses new ones and every request starts failing.
_collection_cache = None


def _collection():
    global _collection_cache
    if _collection_cache is None:
        vx = vecs.create_client(config.SUPABASE_DB_URL)
        # vecs builds its engine with SQLAlchemy's defaults (pool_size 5 plus
        # max_overflow 10), which is 15 connections: the entire budget of a
        # Supabase session pooler, from one client. Swap in a small pool so we
        # leave room for ingest runs and anything else that connects.
        # pool_pre_ping checks a connection before handing it out, which matters
        # because this host sleeps and its connections die while it is idle.
        vx.engine.dispose()
        vx.engine = create_engine(
            config.SUPABASE_DB_URL,
            pool_size=2,
            max_overflow=1,
            pool_pre_ping=True,
            pool_recycle=300,
        )
        vx.Session = sessionmaker(vx.engine)
        _collection_cache = vx.get_or_create_collection(
            name=config.COLLECTION_NAME, dimension=config.EMBED_DIM
        )
    return _collection_cache


def upsert(records):
    """records: list of (id, vector, metadata). Re-running with the same ids
    replaces those rows instead of duplicating them."""
    col = _collection()
    col.upsert(records=records)
    col.create_index()  # builds/refreshes the similarity-search index


def search(query_vector, corpus, k):
    """Return [(metadata, similarity), ...] for the k nearest chunks in this corpus,
    nearest first. similarity is 1 - cosine_distance (higher = more similar)."""
    try:
        results = _query(_collection(), query_vector, corpus, k)
    except Exception:
        # The host sleeps when idle, so a pooled connection can be dead by the
        # time the next visitor arrives. Drop the cached client and try once more.
        global _collection_cache
        _collection_cache = None
        results = _query(_collection(), query_vector, corpus, k)
    # each result is (id, distance, metadata)
    return [(metadata, 1 - distance) for (_id, distance, metadata) in results]


def _query(col, query_vector, corpus, k):
    return col.query(
        data=query_vector,
        limit=k,
        filters={"corpus": {"$eq": corpus}},
        measure="cosine_distance",
        include_value=True,
        include_metadata=True,
    )
