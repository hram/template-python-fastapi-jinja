import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from app.config import get_settings

# Схема БД. Для одного небольшого портала простых миграций «CREATE TABLE IF NOT
# EXISTS» достаточно; при росте проекта замените на полноценный мигратор.
_SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Открыть соединение с БД. Коммитит при успешном выходе, всегда закрывает.

    Путь к БД читается из настроек на каждый вызов — это позволяет тестам
    подменять базу через переменную окружения.
    """
    settings = get_settings()
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Создать таблицы, если их ещё нет. Вызывается на старте приложения."""
    with get_connection() as conn:
        conn.executescript(_SCHEMA)
