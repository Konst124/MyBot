"""Основная логика бота: добавление задач, список, экспорт в CSV."""

import logging
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, Message

from database.repository import add_task, get_all_tasks
from keyboards.reply import (
    BTN_ADD,
    BTN_CANCEL,
    BTN_CSV,
    BTN_LIST,
    cancel_kb,
    main_menu_kb,
)
from services.csv_export import build_csv
from services.task_list import format_task_list

logger = logging.getLogger(__name__)

router = Router()


# --- Машина состояний (FSM) -------------------------------------------------
# Она нужна, чтобы бот «помнил»: пользователь сейчас вводит задачу,
# и его следующее сообщение — это текст задачи, а не обычный вопрос.
class AddTaskStates(StatesGroup):
    waiting_for_text = State()  # ждём текст задачи


# --- /add — начать добавление задачи ----------------------------------------
@router.message(Command("add"))
@router.message(F.text == BTN_ADD)  # та же команда по кнопке меню
async def cmd_add(message: Message, state: FSMContext) -> None:
    """Переводит бота в режим ожидания текста задачи."""
    await state.set_state(AddTaskStates.waiting_for_text)
    await message.answer(
        "Напишите текст задачи одним сообщением.\n"
        f"Или нажмите «{BTN_CANCEL}», чтобы передумать.",
        reply_markup=cancel_kb(),
    )


# --- «Отмена» во время ввода (должна быть объявлена ДО ловца текста) --------
@router.message(AddTaskStates.waiting_for_text, Command("cancel"))
@router.message(AddTaskStates.waiting_for_text, F.text == BTN_CANCEL)
async def cancel_add(message: Message, state: FSMContext) -> None:
    """Отменяет ввод задачи и возвращает главное меню."""
    await state.clear()
    await message.answer("Отменено. Возвращаю главное меню.", reply_markup=main_menu_kb())


# --- Приём текста задачи ------------------------------------------------------
@router.message(AddTaskStates.waiting_for_text, F.text)
async def save_task(message: Message, state: FSMContext) -> None:
    """Сохраняет следующее сообщение пользователя как задачу."""
    text = message.text.strip()
    if not text:
        await message.answer("Текст задачи пустой. Напишите его словами.")
        return

    # message.from_user.full_name — имя и фамилия пользователя в Telegram.
    user = message.from_user.full_name
    task_id = add_task(text=text, user=user)
    await state.clear()  # выходим из режима ввода
    logger.info("Добавлена задача №%s от %s", task_id, user)
    await message.answer(f"Задача №{task_id} добавлена ✅", reply_markup=main_menu_kb())


# --- /list — показать все задачи ---------------------------------------------
@router.message(Command("list"))
@router.message(F.text == BTN_LIST)
async def cmd_list(message: Message) -> None:
    """Выводит все задачи из базы одним сообщением."""
    tasks = get_all_tasks()
    await message.answer(format_task_list(tasks))


# --- /list_csv — отправить список файлом -------------------------------------
@router.message(Command("list_csv"))
@router.message(F.text == BTN_CSV)
async def cmd_list_csv(message: Message) -> None:
    """Отправляет CSV-файл со всеми задачами."""
    tasks = get_all_tasks()
    if not tasks:
        await message.answer("Список пуст — экспортировать нечего. Сначала добавьте задачи через /add")
        return

    # Собираем CSV в памяти и упаковываем для отправки через Telegram.
    csv_bytes = build_csv(tasks)
    filename = f"tasks_{datetime.now():%Y-%m-%d_%H-%M}.csv"
    file = BufferedInputFile(csv_bytes, filename=filename)
    await message.answer_document(file, caption=f"Задач в файле: {len(tasks)}")


# --- Защита: в режиме ввода прислали НЕ текст --------------------------------
@router.message(AddTaskStates.waiting_for_text)
async def not_a_text(message: Message) -> None:
    """Ловит стикеры, фото, голосовые и просит прислать текст."""
    await message.answer("Пришлите, пожалуйста, текстовое сообщение.")
