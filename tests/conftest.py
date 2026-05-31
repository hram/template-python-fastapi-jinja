from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    """TestClient с изолированной БД в tmp-каталоге на каждый тест."""
    monkeypatch.setenv("PORTAL_DATABASE_PATH", str(tmp_path / "test.sqlite3"))
    get_settings.cache_clear()

    from app.main import create_app

    app = create_app()
    with TestClient(app) as test_client:  # триггерит lifespan → init_db()
        yield test_client

    get_settings.cache_clear()
