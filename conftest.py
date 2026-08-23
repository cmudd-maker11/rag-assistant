"""Loaded by pytest before it collects any test files. Importing config runs
load_dotenv(), so the integration tests see the .env keys when they decide
whether to skip."""
import config  # noqa: F401
