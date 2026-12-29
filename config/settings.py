"""Настройки бота: токен и путь к базе данных."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Папка проекта: settings.py лежит в config/, поэтому поднимаемся
# на один уровень вверх — там ищем файл .env с настройками.
BASE_DIR = Path(__file__).resolve().parent.parent

# Читаем .env и подкладываем его значения в переменные окружения.
# Теперь токен достаточно записать в файл .env рядом с main.py.
# Если переменная уже задана в системе, используется она, а не файл.
load_dotenv(BASE_DIR / ".env")


@dataclass
class Config:
    """Простой контейнер со всеми настройками проекта."""

    bot_token: str
    db_path: str
    # Адрес прокси для доступа к Telegram (socks5://... или http://...).
    # Пустая строка — работать напрямую, без прокси.
    proxy_url: str


def load_config() -> Config:
    """Собирает настройки из переменных окружения.

    BOT_TOKEN — токен от @BotFather (нужен для запуска бота);
    DB_PATH   — путь к файлу SQLite (по умолчанию bot.db рядом с проектом);
    PROXY_URL — необязательный адрес прокси, если Telegram заблокирован
                в вашей сети (например: socks5://127.0.0.1:1080).

    Значения берутся из файла .env в корне проекта (см. load_dotenv выше)
    или из обычных переменных окружения, если они заданы.

    Токен НЕ храним в коде: так он не попадёт в git,
    если проект загрузить в репозиторий (.env добавлен в .gitignore).
    """
    return Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        db_path=os.getenv("DB_PATH", "bot.db"),
        proxy_url=os.getenv("PROXY_URL", ""),
    )
    return Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        db_path=os.getenv("DB_PATH", "bot.db"),
    )
