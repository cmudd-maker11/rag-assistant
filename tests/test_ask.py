import os
import pytest

pytestmark = pytest.mark.skipif(
    not (
        os.environ.get("VOYAGE_API_KEY")
        and os.environ.get("ANTHROPIC_API_KEY")
        and os.environ.get("SUPABASE_DB_URL")
    ),
    reason="needs Voyage + Anthropic + Supabase (run after Task 11 ingest)",
)

import ask


def test_unanswerable_question_returns_fallback_and_no_sources():
    result = ask.answer("What is the airspeed velocity of an unladen swallow?")
    assert result["answer"] == ask.FALLBACK
    assert result["sources"] == []
