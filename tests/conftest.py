import os
import sqlite3
import sys
import tempfile
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_PATH"] = _tmp_db.name

import app.database as db_module  # noqa: E402
import app.routes as routes_module  # noqa: E402
from app import create_app  # noqa: E402


@pytest.fixture(autouse=True)
def _clean_db(tmp_path, monkeypatch):
    db_file = str(tmp_path / "test_livros.db")
    monkeypatch.setenv("DATABASE_PATH", db_file)
    monkeypatch.setattr(db_module, "DATABASE", db_file)

    def _test_get_connection():
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(db_module, "get_connection", _test_get_connection)
    monkeypatch.setattr(routes_module, "get_connection", _test_get_connection)

    db_module.init_db()
    with _test_get_connection() as conn:
        conn.execute("DELETE FROM LIVROS")
        conn.commit()


@pytest.fixture
def client():
    flask_app = create_app()
    flask_app.config["TESTING"] = True

    with flask_app.test_client() as test_client:
        yield test_client
