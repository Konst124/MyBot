"""Точка входа: собирает все части проекта и запускает бота.

Токен бота берётся из файла .env в корне проекта:
создайте .env (можно скопировать .env.example) и впишите в него строку

    BOT_TOKEN=ваш_токен_от_BotFather

Если Telegram заблокирован в вашей сети, добавьте туда же прокси:

    PROXY_URL=socks5://127.0.0.1:1080

затем запустите:

    python main.py
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode

from config.settings import load_config
from database.db import init_db
from handlers import routers


def create_bot(token: str, proxy_url: str) -> Bot:
    """Создаёт объект бота, при необходимости — с прокси.

    Если в .env задан PROXY_URL, все запросы к Telegram пойдут
    через указанный прокси (помогает, когда сеть блокирует Telegram).
    Для SOCKS5-прокси нужен пакет aiohttp-socks (он уже в requirements).
    """
    # MTProto-ссылки вида https://t.me/proxy?server=... — НЕ для ботов:
    # их понимает только приложение Telegram, но не библиотека aiogram.
    if "t.me/proxy" in proxy_url or "t.me/socks" in proxy_url:
        sys.exit(
            "В PROXY_URL вставлена MTProto-ссылка (t.me/proxy) — она не подходит.\n"
            "Такие ссылки работают только внутри приложения Telegram.\n"
            "Боту нужен обычный SOCKS5/HTTP-прокси, например:\n"
            "  PROXY_URL=socks5://127.0.0.1:1080\n"
            "Адрес можно посмотреть в настройках вашего VPN/прокси-клиента."
        )

    # По умолчанию оформляем сообщения HTML-тегами (<b>, <i> и т.д.)
    default_props = DefaultBotProperties(parse_mode=ParseMode.HTML)

    if proxy_url:
        logging.info("Использую прокси: %s", proxy_url)
        session = AiohttpSession(proxy=proxy_url)
        return Bot(token=token, session=session, default=default_props)

    return Bot(token=token, default=default_props)


async def main() -> None:
    # Логи помогают видеть, что происходит: кто запустил бота, какие ошибки.
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    config = load_config()
    if not config.bot_token:
        sys.exit(
            "BOT_TOKEN не задан.\n"
            "Создайте файл .env в корне проекта (можно скопировать .env.example)\n"
            "и впишите в него строку:  BOT_TOKEN=ваш_токен_от_BotFather"
        )

    init_db()  # создаём таблицу tasks, если её ещё нет

    bot = create_bot(config.bot_token, config.proxy_url)
    dp = Dispatcher()
    dp.include_routers(*routers)  # подключаем все обработчики команд

    # Сбрасываем «зависшие» обновления, чтобы бот не отвечал на старые сообщения
    await bot.delete_webhook(drop_pending_updates=True)

    logging.info("Бот запущен, ожидаю сообщения...")
    # start_polling бесконечно спрашивает Telegram о новых сообщениях
    await dp.start_polling(bot)


if __name__ == "__main__":
    # asyncio.run запускает нашу асинхронную функцию main()
    asyncio.run(main())
