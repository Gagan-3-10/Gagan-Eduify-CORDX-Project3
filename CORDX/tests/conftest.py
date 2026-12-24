import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402


@pytest.fixture(scope="session")
def shared_app(tmp_path_factory):
    db = tmp_path_factory.mktemp("db") / "test.db"
    return create_app({"DATABASE_PATH": str(db), "LLM_PROVIDER": "none", "LLM_API_KEY": "", "TESTING": True})


@pytest.fixture()
def client(shared_app):
    return shared_app.test_client()


@pytest.fixture(scope="session")
def bot(shared_app):
    return shared_app.extensions["cordx"]["bot"]
