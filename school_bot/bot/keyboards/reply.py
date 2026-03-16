"""Reply-клавиатуры бота."""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню для обычных пользователей."""
    keyboard = [
        [KeyboardButton(text="📚 Все ДЗ")],
        [KeyboardButton(text="📖 По предмету"), KeyboardButton(text="✅ Мои выполненные")],
        [KeyboardButton(text="📅 Расписание")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_moderator_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню для модераторов."""
    keyboard = [
        [KeyboardButton(text="📚 Все ДЗ")],
        [KeyboardButton(text="📖 По предмету"), KeyboardButton(text="✅ Мои выполненные")],
        [KeyboardButton(text="📅 Расписание")],
        [KeyboardButton(text="⚙️ Управление ДЗ")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню для супер-админа."""
    keyboard = [
        [KeyboardButton(text="📚 Все ДЗ")],
        [KeyboardButton(text="📖 По предмету"), KeyboardButton(text="✅ Мои выполненные")],
        [KeyboardButton(text="📅 Расписание")],
        [KeyboardButton(text="⚙️ Управление")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_admin_management_keyboard() -> ReplyKeyboardMarkup:
    """Панель управления для супер-админа."""
    keyboard = [
        [KeyboardButton(text="➕ Добавить ДЗ"), KeyboardButton(text="🗑 Удалить ДЗ")],
        [KeyboardButton(text="📝 Предметы")],
        [KeyboardButton(text="👥 Модераторы")],
        [KeyboardButton(text="🔙 Назад")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_moderator_management_keyboard() -> ReplyKeyboardMarkup:
    """Панель управления ДЗ для модератора."""
    keyboard = [
        [KeyboardButton(text="➕ Добавить ДЗ"), KeyboardButton(text="🗑 Удалить ДЗ")],
        [KeyboardButton(text="🔙 Назад")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены."""
    keyboard = [[KeyboardButton(text="❌ Отмена")]]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_skip_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопками пропуска и отмены."""
    keyboard = [
        [KeyboardButton(text="⏭ Пропустить")],
        [KeyboardButton(text="❌ Отмена")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_subjects_panel_keyboard() -> ReplyKeyboardMarkup:
    """Меню управления предметами."""
    keyboard = [
        [KeyboardButton(text="➕ Добавить предмет"), KeyboardButton(text="🗑 Удалить предмет")],
        [KeyboardButton(text="🔙 Назад")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_moderators_panel_keyboard() -> ReplyKeyboardMarkup:
    """Меню управления модераторами."""
    keyboard = [
        [KeyboardButton(text="➕ Добавить модератора"), KeyboardButton(text="🗑 Удалить модератора")],
        [KeyboardButton(text="📋 Список модераторов")],
        [KeyboardButton(text="🔙 Назад")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_schedule_keyboard(is_mod: bool = False) -> ReplyKeyboardMarkup:
    """Меню расписания."""
    keyboard = [[KeyboardButton(text="🔙 Назад")]]
    if is_mod:
        keyboard.insert(0, [KeyboardButton(text="✏️ Изменить расписание")])
        keyboard.insert(1, [KeyboardButton(text="🗑 Удалить день")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


DAYS_OF_WEEK = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]


def get_days_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура выбора дня недели."""
    keyboard = [
        [KeyboardButton(text=DAYS_OF_WEEK[0]), KeyboardButton(text=DAYS_OF_WEEK[1])],
        [KeyboardButton(text=DAYS_OF_WEEK[2]), KeyboardButton(text=DAYS_OF_WEEK[3])],
        [KeyboardButton(text=DAYS_OF_WEEK[4]), KeyboardButton(text=DAYS_OF_WEEK[5])],
        [KeyboardButton(text="❌ Отмена")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
