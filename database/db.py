"""Низкоуровневая работа с SQLite: подключение и создание таблицы."""

import sqlite3
from contextlib import contextmanager

from config.settings import load_config

config = load_config()

# SQL-запрос на создание таблицы задач.
# "IF NOT EXISTS" не даст упасть, если таблица уже создана при прошлом запуске.
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,       -- номер задачи
    text       TEXT    NOT NULL,                        -- текст задачи
    user       TEXT    NOT NULL,                        -- кто добавил (имя в Telegram)
    created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP  -- когда добавили
);
"""


@contextmanager
def db_connection():
    """Открывает соединение с базой и гарантирует его закрытие.

    Использовать так:
        with db_connection() as conn:
            conn.execute(...)

    После выхода из блока изменения автоматически сохраняются (commit),
    а соединение закрывается даже при ошибке.
    """
    conn = sqlite3.connect(config.db_path)
    conn.row_factory = sqlite3.Row  # строки из БД можно читать как словари
    try:
        yield conn
        conn.commit()  # сохраняем изменения
    finally:
        conn.close()


def init_db() -> None:
    """Создаёт таблицу tasks, если её ещё нет. Вызывается при старте бота."""
    with db_connection() as conn:
        conn.execute(CREATE_TABLE_SQL)
