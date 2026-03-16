"""Обработчики команд /start и /help."""

import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.db.queries import is_moderator
from bot.keyboards.reply import get_admin_keyboard, get_main_keyboard, get_moderator_keyboard
from config.settings import SUPER_ADMIN_ID

logger = logging.getLogger(__name__)
router = Router()


async def get_keyboard_for_user(user_id: int):
    """Возвращает клавиатуру в зависимости от роли пользователя."""
    if user_id == SUPER_ADMIN_ID:
        return get_admin_keyboard()
    if await is_moderator(user_id):
        return get_moderator_keyboard()
    return get_main_keyboard()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Обработчик команды /start. Приветствует пользователя."""
    try:
        await state.clear()
        user_id = message.from_user.id
        name = message.from_user.first_name or "ученик"
        keyboard = await get_keyboard_for_user(user_id)

        await message.answer(
            f"👋 Привет, {name}!\n\n"
            "📚 Я помогу тебе следить за домашними заданиями.\n\n"
            "Выбери действие в меню ниже:",
            reply_markup=keyboard,
        )
        logger.info("Пользователь %s (%s) запустил бота", user_id, name)
    except Exception as e:
        logger.error("Ошибка в cmd_start: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка. Попробуй позже.")


@router.message(F.text == "❌ Отмена")
async def cancel_handler(message: Message, state: FSMContext) -> None:
    """Универсальный обработчик отмены — сбрасывает состояние и возвращает в главное меню."""
    await state.clear()
    keyboard = await get_keyboard_for_user(message.from_user.id)
    await message.answer("🏠 Главное меню", reply_markup=keyboard)


@router.message(F.text == "🔙 Назад")
async def back_handler(message: Message, state: FSMContext) -> None:
    """Возвращает в главное меню."""
    await state.clear()
    keyboard = await get_keyboard_for_user(message.from_user.id)
    await message.answer("🏠 Главное меню", reply_markup=keyboard)
