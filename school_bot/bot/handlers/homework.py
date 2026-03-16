"""Обработчики для просмотра и управления домашними заданиями."""

import logging
from datetime import datetime
from typing import Optional

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.db.queries import (
    add_homework,
    delete_homework,
    get_all_homework,
    get_done_ids,
    get_homework_by_id,
    get_homework_by_subject,
    get_my_done_homework,
    get_subjects,
    is_moderator,
    mark_done,
    unmark_done,
)
from bot.keyboards.inline import (
    get_confirm_delete_keyboard,
    get_homework_list_keyboard,
    get_subjects_keyboard,
)
from bot.keyboards.reply import (
    get_cancel_keyboard,
    get_moderator_management_keyboard,
    get_skip_keyboard,
)
from bot.states.forms import AddHomework

logger = logging.getLogger(__name__)
router = Router()


def format_homework_text(homework: list[dict], done_ids: set[int]) -> str:
    """Форматирует список ДЗ в читаемый текст."""
    if not homework:
        return "📭 Домашних заданий нет."

    lines = []
    current_subject = None

    for hw in homework:
        subject = hw.get("subject_name", "")
        if subject != current_subject:
            current_subject = subject
            lines.append(f"\n📖 <b>{subject}</b>")

        done = "✅" if hw["id"] in done_ids else "📌"
        date_str = f" | до {hw['due_date']}" if hw.get("due_date") else ""
        lines.append(f"  {done} {hw['description']}{date_str}")

    return "\n".join(lines).strip()


# --- Управление ДЗ (модератор) ---

@router.message(F.text == "⚙️ Управление ДЗ")
async def moderator_management(message: Message) -> None:
    """Панель управления ДЗ для модератора."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 У тебя нет прав для этого действия.")
            return
        await message.answer(
            "⚙️ <b>Управление ДЗ</b>\n\nВыбери действие:",
            reply_markup=get_moderator_management_keyboard(),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в moderator_management: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


# --- Просмотр всех ДЗ ---

@router.message(F.text == "📚 Все ДЗ")
async def show_all_homework(message: Message) -> None:
    """Показывает все домашние задания."""
    try:
        homework = await get_all_homework()
        done_ids = await get_done_ids(message.from_user.id)
        text = format_homework_text(homework, done_ids)

        if not homework:
            await message.answer(text)
            return

        keyboard = get_homework_list_keyboard(homework, done_ids, action="toggle")
        await message.answer(
            f"📚 <b>Все домашние задания:</b>\n\n{text}\n\n"
            "👇 Нажми на ДЗ чтобы отметить выполненным:",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в show_all_homework: %s", e, exc_info=True)
        await message.answer("⚠️ Не удалось загрузить ДЗ.")


# --- Мои выполненные ---

@router.message(F.text == "✅ Мои выполненные")
async def show_my_done(message: Message) -> None:
    """Показывает выполненные ДЗ пользователя."""
    try:
        done_hw = await get_my_done_homework(message.from_user.id)
        if not done_hw:
            await message.answer("📭 Ты ещё не отметил ни одного ДЗ как выполненное.")
            return

        done_ids = {hw["id"] for hw in done_hw}
        keyboard = get_homework_list_keyboard(done_hw, done_ids, action="toggle")
        lines = []
        for hw in done_hw:
            date_str = f" | до {hw['due_date']}" if hw.get("due_date") else ""
            lines.append(f"✅ <b>{hw['subject_name']}</b>: {hw['description']}{date_str}")

        text = "\n".join(lines)
        await message.answer(
            f"✅ <b>Мои выполненные ДЗ:</b>\n\n{text}\n\n"
            "👇 Нажми чтобы снять отметку:",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error("Ошибка в show_my_done: %s", e, exc_info=True)
        await message.answer("⚠️ Не удалось загрузить выполненные ДЗ.")


# --- Просмотр по предмету ---

@router.message(F.text == "📖 По предмету")
async def choose_subject_for_view(message: Message) -> None:
    """Предлагает выбрать предмет для просмотра ДЗ."""
    try:
        subjects = await get_subjects()
        if not subjects:
            await message.answer("📭 Предметов пока нет.")
            return
        keyboard = get_subjects_keyboard(subjects, action="view")
        await message.answer("📖 Выбери предмет:", reply_markup=keyboard)
    except Exception as e:
        logger.error("Ошибка в choose_subject_for_view: %s", e, exc_info=True)
        await message.answer("⚠️ Не удалось загрузить предметы.")


@router.callback_query(F.data.startswith("subject_view_"))
async def show_homework_by_subject(callback: CallbackQuery) -> None:
    """Показывает ДЗ по выбранному предмету."""
    try:
        subject_id = int(callback.data.split("_")[2])
        homework = await get_homework_by_subject(subject_id)
        done_ids = await get_done_ids(callback.from_user.id)

        if not homework:
            await callback.message.edit_text("📭 По этому предмету ДЗ нет.")
            return

        lines = []
        for hw in homework:
            done = "✅" if hw["id"] in done_ids else "📌"
            date_str = f" | до {hw['due_date']}" if hw.get("due_date") else ""
            lines.append(f"{done} {hw['description']}{date_str}")

        text = "\n".join(lines)
        keyboard = get_homework_list_keyboard(homework, done_ids, action="toggle")
        await callback.message.edit_text(
            f"📖 <b>Домашние задания:</b>\n\n{text}\n\n"
            "👇 Нажми на ДЗ чтобы отметить выполненным:",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в show_homework_by_subject: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка загрузки.", show_alert=True)


# --- Отметка выполнения ---

@router.callback_query(F.data.startswith("hw_toggle_"))
async def toggle_homework_done(callback: CallbackQuery) -> None:
    """Переключает статус выполнения ДЗ для пользователя."""
    try:
        hw_id = int(callback.data.split("_")[2])
        user_id = callback.from_user.id
        done_ids = await get_done_ids(user_id)

        if hw_id in done_ids:
            await unmark_done(user_id, hw_id)
            await callback.answer("↩️ Отметка снята.")
        else:
            await mark_done(user_id, hw_id)
            await callback.answer("✅ Отмечено как выполненное!")

        homework = await get_all_homework()
        new_done_ids = await get_done_ids(user_id)
        keyboard = get_homework_list_keyboard(homework, new_done_ids, action="toggle")
        text = format_homework_text(homework, new_done_ids)
        try:
            await callback.message.edit_text(
                f"📚 <b>Все домашние задания:</b>\n\n{text}\n\n"
                "👇 Нажми на ДЗ чтобы отметить выполненным:",
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        except TelegramBadRequest:
            pass
    except Exception as e:
        logger.error("Ошибка в toggle_homework_done: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)


# --- Добавление ДЗ ---

@router.message(F.text == "➕ Добавить ДЗ")
async def start_add_homework(message: Message, state: FSMContext) -> None:
    """Начинает процесс добавления ДЗ."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 У тебя нет прав для этого действия.")
            return

        subjects = await get_subjects()
        if not subjects:
            await message.answer("📭 Сначала добавь предметы через раздел «Управление».")
            return

        keyboard = get_subjects_keyboard(subjects, action="add_hw")
        await message.answer("📖 Выбери предмет для ДЗ:", reply_markup=keyboard)
        await state.set_state(AddHomework.subject)
    except Exception as e:
        logger.error("Ошибка в start_add_homework: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.callback_query(AddHomework.subject, F.data.startswith("subject_add_hw_"))
async def homework_subject_chosen(callback: CallbackQuery, state: FSMContext) -> None:
    """Сохраняет выбранный предмет и запрашивает описание ДЗ."""
    try:
        subject_id = int(callback.data.split("_")[3])
        await state.update_data(subject_id=subject_id)
        await state.set_state(AddHomework.description)
        await callback.message.edit_text("✏️ Введи описание домашнего задания:")
        await callback.message.answer("Отмена:", reply_markup=get_cancel_keyboard())
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в homework_subject_chosen: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)


@router.message(AddHomework.description, F.text)
async def homework_description_entered(message: Message, state: FSMContext) -> None:
    """Сохраняет описание и запрашивает дату сдачи."""
    await state.update_data(description=message.text)
    await state.set_state(AddHomework.due_date)
    await message.answer(
        "📅 Введи дату сдачи в формате <b>ДД.ММ.ГГГГ</b> или нажми «Пропустить»:",
        reply_markup=get_skip_keyboard(),
        parse_mode="HTML",
    )


@router.message(AddHomework.due_date, F.text)
async def homework_due_date_entered(message: Message, state: FSMContext) -> None:
    """Сохраняет дату и создаёт ДЗ в БД."""
    from bot.handlers.start import get_keyboard_for_user

    due_date: Optional[str] = None

    if message.text != "⏭ Пропустить":
        try:
            dt = datetime.strptime(message.text.strip(), "%d.%m.%Y")
            due_date = dt.strftime("%Y-%m-%d")
        except ValueError:
            await message.answer(
                "⚠️ Неверный формат даты. Введи в формате <b>ДД.ММ.ГГГГ</b> "
                "или нажми «Пропустить»:",
                parse_mode="HTML",
            )
            return

    data = await state.get_data()
    await add_homework(
        subject_id=data["subject_id"],
        description=data["description"],
        due_date=due_date,
        created_by=message.from_user.id,
    )
    await state.clear()

    keyboard = await get_keyboard_for_user(message.from_user.id)
    date_str = f" (до {message.text})" if due_date else ""
    await message.answer(f"✅ ДЗ добавлено{date_str}!", reply_markup=keyboard)
    logger.info("Пользователь %s добавил ДЗ", message.from_user.id)


# --- Удаление ДЗ ---

@router.message(F.text == "🗑 Удалить ДЗ")
async def start_delete_homework(message: Message) -> None:
    """Показывает список ДЗ для удаления."""
    try:
        if not await is_moderator(message.from_user.id):
            await message.answer("🚫 У тебя нет прав для этого действия.")
            return

        homework = await get_all_homework()
        if not homework:
            await message.answer("📭 Домашних заданий нет.")
            return

        keyboard = get_homework_list_keyboard(homework, set(), action="delete")
        await message.answer("🗑 Выбери ДЗ для удаления:", reply_markup=keyboard)
    except Exception as e:
        logger.error("Ошибка в start_delete_homework: %s", e, exc_info=True)
        await message.answer("⚠️ Произошла ошибка.")


@router.callback_query(F.data.startswith("hw_delete_"))
async def confirm_delete_homework(callback: CallbackQuery) -> None:
    """Запрашивает подтверждение удаления ДЗ."""
    try:
        if not await is_moderator(callback.from_user.id):
            await callback.answer("🚫 Нет прав.", show_alert=True)
            return

        hw_id = int(callback.data.split("_")[2])
        hw = await get_homework_by_id(hw_id)
        if not hw:
            await callback.answer("⚠️ ДЗ не найдено.", show_alert=True)
            return

        keyboard = get_confirm_delete_keyboard("hw", hw_id)
        await callback.message.edit_text(
            f"🗑 Удалить ДЗ?\n\n📖 <b>{hw['subject_name']}</b>\n📌 {hw['description']}",
            reply_markup=keyboard,
            parse_mode="HTML",
        )
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в confirm_delete_homework: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)


@router.callback_query(F.data.startswith("confirm_delete_hw_"))
async def execute_delete_homework(callback: CallbackQuery) -> None:
    """Удаляет ДЗ после подтверждения."""
    try:
        if not await is_moderator(callback.from_user.id):
            await callback.answer("🚫 Нет прав.", show_alert=True)
            return

        hw_id = int(callback.data.split("_")[3])
        success = await delete_homework(hw_id)

        if success:
            await callback.message.edit_text("✅ ДЗ удалено.")
            logger.info("Пользователь %s удалил ДЗ %s", callback.from_user.id, hw_id)
        else:
            await callback.message.edit_text("⚠️ ДЗ не найдено.")
        await callback.answer()
    except Exception as e:
        logger.error("Ошибка в execute_delete_homework: %s", e, exc_info=True)
        await callback.answer("⚠️ Ошибка.", show_alert=True)


@router.callback_query(F.data == "cancel_delete")
async def cancel_delete(callback: CallbackQuery) -> None:
    """Отменяет удаление."""
    await callback.message.edit_text("❌ Удаление отменено.")
    await callback.answer()
