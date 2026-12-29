"""Клавиатуры бота (обычные кнопки под полем ввода)."""

from aiogram.utils.keyboard import ReplyKeyboardBuilder

# Тексты кнопок выносим в константы, чтобы обработчики сообщений
# сравнивали входящие тексты с теми же строками (один источник правды).
BTN_ADD = "➕ Добавить задачу"
BTN_LIST = "📋 Список задач"
BTN_CSV = "📄 Список в CSV"
BTN_CANCEL = "❌ Отмена"


def main_menu_kb():
    """Главное меню: три кнопки в два ряда."""
    kb = ReplyKeyboardBuilder()
    kb.button(text=BTN_ADD)
    kb.button(text=BTN_LIST)
    kb.button(text=BTN_CSV)
    kb.adjust(2, 1)  # в первом ряду 2 кнопки, во втором 1
    # resize_keyboard=True — клавиатура компактная, а не на весь экран
    return kb.as_markup(resize_keyboard=True)


def cancel_kb():
    """Клавиатура с одной кнопкой «Отмена» — показывается при вводе задачи."""
    kb = ReplyKeyboardBuilder()
    kb.button(text=BTN_CANCEL)
    return kb.as_markup(resize_keyboard=True)
