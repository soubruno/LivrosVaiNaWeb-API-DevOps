import sys
from pathlib import Path
import pytest
from app import create_app


ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_livros.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))

    import app.database as db_module
    monkeypatch.setattr(db_module, "DATABASE", str(db_file))

    flask_app = create_app()
    flask_app.config["TESTING"] = True

    with flask_app.test_client() as test_client:
        yield test_client
