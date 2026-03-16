"""Обработчики для расписания."""

import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.db.queries import delete_schedule_day, get_schedule, is_moderator, set_schedule_day
from bot.keyboards.reply import (
    DAYS_OF_WEEK,
    get_cancel_keyboard,
    get_days_keyboard,
    get_schedule_keyboard,
)
from bot.states.forms import AddSchedule

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.text == "📅 Расписание")
async def show_schedule(message: Message) -> None:
    """Показывает расписание."""
    try:
        schedule = await get_schedule()
        is_mod = await is_moderator(message.from_user.id)

        if not schedule:
            await message.answer(
                "📅 Расписание пока не добавлено.",
                reply_markup=get_schedule_keyboard(is_mod=is_mod),
            )
            return

        lines = []
        for entry in schedule:
            lines.append(f"📆 <b>{entry['day']}</b>\n{entry['lessons']}")

        text = "\n\n".join(lines)
        await message.answer(
            f"📅 <b>Расписание:</b>\n\n{text}",
            reply_markup=get_schedule_keyboard(is_mod=is_mod),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в show_schedule: %s", e, exc_info=True)
        await message.answer("⚠️ Не удалось загрузить расписание.")


@router.message(F.text == "✏️ Изменить расписание")
async def start_edit_schedule(message: Message, state: FSMContext) -> None:
    """Начинает редактирование расписания."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        await state.set_state(AddSchedule.day)
        await message.answer(
            "📆 Выбери день недели:",
            reply_markup=get_days_keyboard(),
        )
    except Exception as e:
        logger.error("Ошибка в start_edit_schedule: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.message(AddSchedule.day, F.text.in_(DAYS_OF_WEEK))
async def schedule_day_chosen(message: Message, state: FSMContext) -> None:
    """Сохраняет день и запрашивает уроки."""
    await state.update_data(day=message.text)
    await state.set_state(AddSchedule.lessons)
    await message.answer(
        f"✏️ Введи уроки для <b>{message.text}</b>.\n\n"
        "Каждый урок с новой строки, например:\n"
        "1. Математика\n2. Русский\n3. Физика",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML",
    )


@router.message(AddSchedule.lessons, F.text)
async def schedule_lessons_entered(message: Message, state: FSMContext) -> None:
    """Сохраняет расписание дня."""
    from bot.handlers.start import get_keyboard_for_user

    data = await state.get_data()
    await set_schedule_day(day=data["day"], lessons=message.text)
    await state.clear()

    keyboard = await get_keyboard_for_user(message.from_user.id)
    await message.answer(
        f"✅ Расписание на <b>{data['day']}</b> сохранено.",
        reply_markup=keyboard,
        parse_mode="HTML",
    )
    logger.info("Пользователь %s обновил расписание на %s", message.from_user.id, data["day"])


@router.message(F.text == "🗑 Удалить день")
async def start_delete_schedule(message: Message, state: FSMContext) -> None:
    """Начинает удаление дня из расписания."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 Нет прав.")
            return

        await state.set_state(AddSchedule.day)
        await message.answer(
            "📆 Выбери день для удаления:",
            reply_markup=get_days_keyboard(),
        )
    except Exception as e:
        logger.error("Ошибка в start_delete_schedule: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")
