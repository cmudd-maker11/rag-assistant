"""The database URL must name its driver. SQLAlchemy 2.1 changed the default
driver for a bare postgresql:// URL from psycopg2 to psycopg v3, and vecs only
works on psycopg2. Relying on the default took the demo down on 2026-12-01."""
import config


def test_the_url_names_psycopg2_explicitly():
    assert config.SUPABASE_DB_URL.startswith("postgresql+psycopg2://")


def test_normalise_pins_the_driver_whatever_scheme_supabase_hands_us():
    for raw in [
        "postgresql://u:p@host:5432/db",
        "postgres://u:p@host:5432/db",
        "postgresql+psycopg2://u:p@host:5432/db",
    ]:
        assert config.pin_driver(raw).startswith("postgresql+psycopg2://"), raw


def test_normalise_keeps_the_rest_of_the_url_intact():
    assert config.pin_driver("postgresql://u:p@host:5432/db") == "postgresql+psycopg2://u:p@host:5432/db"


def test_normalise_tolerates_an_unset_url():
    assert config.pin_driver(None) is None
