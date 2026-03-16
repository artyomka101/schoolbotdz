"""Inline-клавиатуры бота."""

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_subjects_keyboard(subjects: list[dict], action: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора предмета.

    Args:
        subjects: Список предметов из БД.
        action: Действие — 'view', 'add_hw', 'delete'.
    """
    builder = InlineKeyboardBuilder()
    for subject in subjects:
        builder.button(
            text=subject["name"],
            callback_data=f"subject_{action}_{subject['id']}",
        )
    builder.adjust(2)
    return builder.as_markup()


def get_homework_list_keyboard(
    homework: list[dict],
    done_ids: set[int],
    action: str,
) -> InlineKeyboardMarkup:
    """Клавиатура со списком ДЗ.

    Args:
        homework: Список ДЗ из БД.
        done_ids: Множество ID выполненных ДЗ пользователя.
        action: Действие — 'toggle' (отметить) или 'delete'.
    """
    builder = InlineKeyboardBuilder()
    for hw in homework:
        done_mark = "✅ " if hw["id"] in done_ids else ""
        date_str = f" ({hw['due_date']})" if hw.get("due_date") else ""
        subject = hw.get("subject_name", "")
        prefix = f"[{subject}] " if subject else ""
        label = f"{done_mark}{prefix}{hw['description'][:30]}{date_str}"
        builder.button(
            text=label,
            callback_data=f"hw_{action}_{hw['id']}",
        )
    builder.adjust(1)
    return builder.as_markup()


def get_confirm_delete_keyboard(entity: str, entity_id: int) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения удаления.

    Args:
        entity: Тип сущности — 'hw' или 'subject'.
        entity_id: ID сущности.
    """
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да, удалить", callback_data=f"confirm_delete_{entity}_{entity_id}")
    builder.button(text="❌ Отмена", callback_data="cancel_delete")
    builder.adjust(2)
    return builder.as_markup()
