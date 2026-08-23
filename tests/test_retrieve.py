import os
import pytest

pytestmark = pytest.mark.skipif(
    not (os.environ.get("VOYAGE_API_KEY") and os.environ.get("SUPABASE_DB_URL")),
    reason="needs Voyage + Supabase (run after Task 11 ingest)",
)

from retrieve import retrieve


def test_estimate_question_finds_pricing_or_faq():
    hits = retrieve("Are estimates free?")
    assert hits, "expected at least one relevant chunk"
    sources = {h["source"] for h in hits}
    assert sources & {"pricing.md", "faq.md"}, f"unexpected sources: {sources}"
