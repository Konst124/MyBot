"""Простые команды: /start и /help."""

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from keyboards.reply import main_menu_kb

# Роутер — «пачка» обработчиков. В main.py его подключат к диспетчеру.
router = Router()

# Общий текст приветствия и справки, чтобы не дублировать его в коде.
HELP_TEXT = (
    "Я бот для общего списка задач команды.\n\n"
    "Что я умею:\n"
    "• /add — добавить задачу\n"
    "• /list — показать все задачи\n"
    "• /list_csv — скачать список файлом CSV\n\n"
    "Или пользуйтесь кнопками ниже 👇"
)


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Приветствие + главное меню с кнопками."""
    name = message.from_user.first_name
    await message.answer(
        f"Привет, {name}!\n\n{HELP_TEXT}",
        reply_markup=main_menu_kb(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Краткая справка — тот же текст, что и в /start."""
    await message.answer(HELP_TEXT, reply_markup=main_menu_kb())
