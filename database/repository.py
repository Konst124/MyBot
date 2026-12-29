"""Работа с задачами: добавление и получение (слой доступа к данным)."""

from dataclasses import dataclass

from database.db import db_connection


@dataclass
class Task:
    """Одна задача из таблицы tasks."""

    id: int
    text: str
    user: str
    created_at: str


def add_task(text: str, user: str) -> int:
    """Сохраняет новую задачу и возвращает её номер (id).

    created_at подставится сам — в таблице стоит DEFAULT CURRENT_TIMESTAMP.
    Знаки "?" в запросе защищают от SQL-инъекций.
    """
    with db_connection() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (text, user) VALUES (?, ?)",
            (text, user),
        )
        return int(cur.lastrowid)


def get_all_tasks() -> list[Task]:
    """Возвращает все задачи в порядке добавления."""
    with db_connection() as conn:
        rows = conn.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id"
        ).fetchall()
        # sqlite3.Row превращается в dict, а dict распаковывается в объект Task
        return [Task(**dict(row)) for row in rows]
