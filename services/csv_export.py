"""Формирование CSV-файла со списком задач."""

import csv
import io

from database.repository import Task


def build_csv(tasks: list[Task]) -> bytes:
    """Собирает CSV в памяти и возвращает его в виде байтов.

    csv.writer обычно пишет в файл на диске, но нам файл не нужен —
    io.StringIO работает как «файл в оперативной памяти».
    """
    buffer = io.StringIO()
    # Разделитель ";" выбран специально: его понимает русский Excel.
    writer = csv.writer(buffer, delimiter=";")

    writer.writerow(["id", "text", "user", "created_at"])  # заголовки колонок
    for task in tasks:
        writer.writerow([task.id, task.text, task.user, task.created_at])

    # encode("utf-8-sig") добавляет BOM-метку, чтобы кириллица
    # корректно открывалась в Excel двойным щелчком по файлу.
    return buffer.getvalue().encode("utf-8-sig")
