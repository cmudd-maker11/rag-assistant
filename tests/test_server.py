"""The /ask contract: CORS locked to known client sites, and one deployment
serving several client corpora without them leaking into each other."""
import pytest
from fastapi.testclient import TestClient

import config
import server


@pytest.fixture
def client(monkeypatch):
    # Never call Voyage, Supabase or Claude from a unit test. Echo what was asked for.
    monkeypatch.setattr(
        server.ask, "answer",
        lambda question, corpus=None: {"answer": f"{corpus}:{question}", "sources": []},
    )
    return TestClient(server.app)


def test_browser_on_a_client_site_is_allowed(client):
    origin = "https://teslaelectricllc.com"
    r = client.post("/ask", json={"question": "do you do hot tubs"}, headers={"Origin": origin})
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == origin


def test_browser_on_an_unknown_site_gets_no_cors_grant(client):
    r = client.post("/ask", json={"question": "hi"}, headers={"Origin": "https://not-ours.example"})
    assert r.headers.get("access-control-allow-origin") is None


def test_preflight_succeeds_for_a_client_site(client):
    r = client.options(
        "/ask",
        headers={
            "Origin": "https://teslaelectricllc.com",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert r.status_code == 200


def test_a_question_routes_to_the_corpus_it_names(client):
    r = client.post("/ask", json={"question": "hours", "corpus": "tesla-electric"})
    assert r.status_code == 200
    assert r.json()["answer"].startswith("tesla-electric:")


def test_omitting_the_corpus_uses_the_default(client):
    r = client.post("/ask", json={"question": "hours"})
    assert r.json()["answer"].startswith(f"{config.DEFAULT_CORPUS}:")


def test_an_unregistered_corpus_is_refused(client):
    r = client.post("/ask", json={"question": "hours", "corpus": "someone-elses-client"})
    assert r.status_code == 400


def test_the_public_sample_corpus_ships_with_this_repo():
    assert config.CORPORA["sample-business"].is_dir()


def test_no_client_corpus_lives_inside_this_public_repo():
    """Client documents carry a real person's phone, licence and email. They belong
    in the private repo, not in a public one."""
    here = config.CORPORA["sample-business"].parent
    for slug, path in config.CORPORA.items():
        if slug == "sample-business":
            continue
        assert here not in path.resolve().parents, f"{slug} would publish client data"


def test_tesla_electric_is_registered():
    assert "tesla-electric" in config.CORPORA
