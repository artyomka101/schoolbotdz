"""Обработчики для управления предметами."""

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.db.queries import add_subject, delete_subject, get_subjects, is_moderator
from bot.keyboards.inline import get_confirm_delete_keyboard, get_subjects_keyboard
from bot.keyboards.reply import get_cancel_keyboard
from bot.states.forms import AddSubject

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "➕ Добавить предмет")
async def start_add_subject(message: Message, state: FSMContext) -> None:
    """Начинает процесс добавления предмета."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 У тебя нет прав для этого действия.")
            return
        await state.set_state(AddSubject.name)
        await message.answer("✏️ Введи название предмета:", reply_markup=get_cancel_keyboard())
    except Exception as e:
        logger.error("Ошибка в start_add_subject: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(AddSubject.name, F.text)
async def subject_name_entered(message: Message, state: FSMContext) -> None:
    """Сохраняет новый предмет в БД."""
    from bot.handlers.start import get_keyboard_for_user

    name = message.text.strip()
    if len(name) < 2:
        await message.answer("⚠️ Название слишком короткое. Введи ещё раз:")
        return

    success = await add_subject(name)
    await state.clear()
    keyboard = await get_keyboard_for_user(message.from_user.id)

    if success:
        await message.answer(f"✅ Предмет «{name}» добавлен.", reply_markup=keyboard)
        logger.info("Пользователь %s добавил предмет '%s'", message.from_user.id, name)
    else:
        await message.answer(f"⚠️ Предмет «{name}» уже существует.", reply_markup=keyboard)


@router.message(F.text == "🗑 Удалить предмет")
async def start_delete_subject(message: Message) -> None:
    """Показывает список предметов для удаления."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 У тебя нет прав для этого действия.")
            return
        subjects = await get_subjects()
        if not subjects:
            await message.answer("📭 Предметов нет.")
            return
        keyboard = get_subjects_keyboard(subjects, action="delete")
        await message.answer(
            "🗑 Выбери предмет для удаления:\n⚠️ <i>Все ДЗ этого предмета тоже удалятся.</i>",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в start_delete_subject: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.callback_query(F.data.startswith("subject_delete_"))
async def confirm_delete_subject(callback: CallbackQuery) -> None:
    """Запрашивает подтверждение удаления предмета."""
    try:
        if not await is_moderator(callback.from_user.id):
            await callback.answer("🚫 Нет прав.", show_alert=True)
            return
        subject_id = int(callback.data.split("_")[2])
        subjects = await get_subjects()
        subject = next((s for s in subjects if s["id"] == subject_id), None)
        if not subject:
            await callback.answer("⚠️ Предмет не найден.", show_alert=True)
            return
        keyboard = get_confirm_delete_keyboard("subject", subject_id)
        await callback.message.edit_text(
            f"🗑 Удалить предмет <b>«{subject['name']}»</b>?\n\n"
            "⚠️ <i>Все ДЗ этого предмета тоже удалятся.</i>",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в confirm_delete_subject: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)


@router.callback_query(F.data.startswith("confirm_delete_subject_"))
async def execute_delete_subject(callback: CallbackQuery) -> None:
    """Удаляет предмет после подтверждения."""
    try:
        if not await is_moderator(callback.from_user.id):
            await callback.answer("🚫 Нет прав.", show_alert=True)
            return
        subject_id = int(callback.data.split("_")[3])
        success = await delete_subject(subject_id)
        if success:
            await callback.message.edit_text("✅ Предмет и все его ДЗ удалены.")
            logger.info("Пользователь %s удалил предмет %s", callback.from_user.id, subject_id)
        else:
            await callback.message.edit_text("⚠️ Предмет не найден.")
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в execute_delete_subject: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)
