"""Форматирование списка задач для отправки в чат."""

import html

from database.repository import Task


def format_task_list(tasks: list[Task]) -> str:
    """Превращает список задач из БД в красивый текст сообщения."""
    if not tasks:
        return "Список задач пуст. Добавьте первую через /add"

    lines = []
    for task in tasks:
        # html.escape экранирует символы < > &, чтобы текст задачи
        # не «сломал» HTML-разметку, которой оформляются сообщения бота.
        safe_text = html.escape(task.text)
        lines.append(f"{task.id}. {safe_text} — {html.escape(task.user)} ({task.created_at})")

    header = f"Всего задач: {len(tasks)}\n\n"
    return header + "\n".join(lines)
