"""Обработчики для управления (супер-админ и модераторы)."""

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.db.queries import add_moderator, get_moderators, remove_moderator
from bot.keyboards.reply import (
    get_admin_management_keyboard,
    get_cancel_keyboard,
    get_moderators_panel_keyboard,
    get_subjects_panel_keyboard,
)
from bot.states.forms import AddModerator, RemoveModerator
from config.settings import SUPER_ADMIN_ID

logger = logging.getLogger(__name__)
router = Router()


def is_super_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь супер-админом."""
    return user_id == SUPER_ADMIN_ID


# --- Панель управления (только супер-админ) ---

@router.message(F.text == "⚙️ Управление")
async def admin_management(message: Message) -> None:
    """Открывает панель управления для супер-админа."""
    try:
        if not is_super_admin(message.from_user.id):
            await message.answer("🚫 Эта функция только для администратора.")
            return
        await message.answer(
            "⚙️ <b>Управление</b>\n\nВыбери раздел:",
            reply_markup=get_admin_management_keyboard(),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в admin_management: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


# --- Предметы (из панели управления) ---

@router.message(F.text == "📝 Предметы")
async def subjects_panel_from_admin(message: Message) -> None:
    """Открывает панель предметов."""
    from bot.db.queries import get_subjects, is_moderator

    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        subjects = await get_subjects()
        text = (
            "📝 <b>Предметы:</b>\n\n" + "\n".join(f"• {s['name']}" for s in subjects)
            if subjects
            else "📭 Предметов пока нет."
        )
        await message.answer(text, reply_markup=get_subjects_panel_keyboard(), parse_mode="HTML")
    except Exception as e:
        logger.error("Ошибка в subjects_panel_from_admin: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


# --- Модераторы ---

@router.message(F.text == "👥 Модераторы")
async def moderators_panel(message: Message) -> None:
    """Открывает панель управления модераторами."""
    try:
        if not is_super_admin(message.from_user.id):
            await message.answer("🚫 Эта функция только для администратора.")
            return

        moderators = await get_moderators()
        if moderators:
            lines = [
                f"• {m['name'] or m['username'] or 'без имени'} (ID: {m['user_id']})"
                for m in moderators
            ]
            text = "👥 <b>Модераторы:</b>\n\n" + "\n".join(lines)
        else:
            text = "👥 Модераторов пока нет."

        await message.answer(text, reply_markup=get_moderators_panel_keyboard(), parse_mode="HTML")
    except Exception as e:
        logger.error("Ошибка в moderators_panel: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(F.text == "📋 Список модераторов")
async def list_moderators(message: Message) -> None:
    """Показывает список модераторов."""
    try:
        if not is_super_admin(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        moderators = await get_moderators()
        if not moderators:
            await message.answer("👥 Модераторов пока нет.")
            return

        lines = [
            f"{i+1}. {m['name'] or 'без имени'} "
            f"(@{m['username'] or '—'}) — <code>{m['user_id']}</code>"
            for i, m in enumerate(moderators)
        ]
        await message.answer(
            "👥 <b>Список модераторов:</b>\n\n" + "\n".join(lines),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в list_moderators: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(F.text == "➕ Добавить модератора")
async def start_add_moderator(message: Message, state: FSMContext) -> None:
    """Начинает процесс добавления модератора — запрашивает ID."""
    try:
        if not is_super_admin(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        await state.set_state(AddModerator.user_id)
        await message.answer(
            "👤 Введи Telegram ID пользователя:\n\n"
            "<i>Узнать ID можно через @userinfobot</i>",
            reply_markup=get_cancel_keyboard(),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в start_add_moderator: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(AddModerator.user_id, F.text)
async def moderator_id_entered(message: Message, state: FSMContext) -> None:
    """Сохраняет ID и запрашивает имя модератора."""
    try:
        new_mod_id = int(message.text.strip())
    except ValueError:
        await message.answer("⚠️ Введи числовой ID. Попробуй ещё раз:")
        return

    if new_mod_id == SUPER_ADMIN_ID:
        await state.clear()
        from bot.handlers.start import get_keyboard_for_user
        keyboard = await get_keyboard_for_user(message.from_user.id)
        await message.answer("⚠️ Ты уже супер-админ.", reply_markup=keyboard)
        return

    await state.update_data(new_mod_id=new_mod_id)
    await state.set_state(AddModerator.username)
    await message.answer(
        "✏️ Введи имя модератора (как его будут видеть в списке):",
        reply_markup=get_cancel_keyboard(),
    )


@router.message(AddModerator.username, F.text)
async def moderator_name_entered(message: Message, state: FSMContext) -> None:
    """Добавляет модератора с именем."""
    from bot.handlers.start import get_keyboard_for_user

    name = message.text.strip()
    data = await state.get_data()
    new_mod_id = data["new_mod_id"]

    success = await add_moderator(new_mod_id, username=None, name=name)
    await state.clear()

    keyboard = await get_keyboard_for_user(message.from_user.id)
    if success:
        await message.answer(
            f"✅ Модератор <b>{name}</b> (ID: <code>{new_mod_id}</code>) добавлен.",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
        logger.info("Добавлен модератор %s (%s)", name, new_mod_id)
    else:
        await message.answer(
            f"⚠️ Пользователь <code>{new_mod_id}</code> уже является модератором.",
            reply_markup=keyboard,
            parse_mode="HTML",
        )


@router.message(F.text == "🗑 Удалить модератора")
async def start_remove_moderator(message: Message, state: FSMContext) -> None:
    """Начинает процесс удаления модератора."""
    try:
        if not is_super_admin(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        moderators = await get_moderators()
        if not moderators:
            await message.answer("👥 Модераторов нет.")
            return

        lines = [
            f"{i+1}. {m['name'] or 'без имени'} — <code>{m['user_id']}</code>"
            for i, m in enumerate(moderators)
        ]
        await state.set_state(RemoveModerator.user_id)
        await message.answer(
            "👥 <b>Модераторы:</b>\n\n" + "\n".join(lines) +
            "\n\n👤 Введи ID модератора для удаления:",
            reply_markup=get_cancel_keyboard(),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в start_remove_moderator: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(RemoveModerator.user_id, F.text)
async def remove_moderator_id_entered(message: Message, state: FSMContext) -> None:
    """Удаляет модератора по введённому ID."""
    from bot.handlers.start import get_keyboard_for_user

    try:
        mod_id = int(message.text.strip())
    except ValueError:
        await message.answer("⚠️ Введи числовой ID. Попробуй ещё раз:")
        return

    success = await remove_moderator(mod_id)
    await state.clear()

    keyboard = await get_keyboard_for_user(message.from_user.id)
    if success:
        await message.answer(
            f"✅ Модератор <code>{mod_id}</code> удалён.",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
        logger.info("Удалён модератор %s", mod_id)
    else:
        await message.answer(
            f"⚠️ Пользователь <code>{mod_id}</code> не найден среди модераторов.",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
