import pytest
from chunking import chunk_text


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []


def test_short_text_is_a_single_chunk():
    assert chunk_text("hello world", chunk_size=200, overlap=40) == ["hello world"]


def test_long_text_splits_into_overlapping_chunks():
    words = [f"w{i}" for i in range(500)]
    text = " ".join(words)
    chunks = chunk_text(text, chunk_size=200, overlap=40)
    # step = 160; starts at 0, 160, 320 -> 3 chunks (the third hits the end)
    assert len(chunks) == 3
    assert len(chunks[0].split()) == 200
    # the overlap: last 40 words of chunk 0 equal the first 40 words of chunk 1
    assert chunks[0].split()[-40:] == chunks[1].split()[:40]


def test_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("a b c d", chunk_size=10, overlap=10)
