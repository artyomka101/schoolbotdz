"""FSM состояния для форм бота."""

from aiogram.fsm.state import State, StatesGroup


class AddHomework(StatesGroup):
    """Состояния для добавления домашнего задания."""

    subject = State()
    description = State()
    due_date = State()


class AddSubject(StatesGroup):
    """Состояния для добавления предмета."""

    name = State()


class AddModerator(StatesGroup):
    """Состояния для добавления модератора."""

    user_id = State()
    username = State()


class RemoveModerator(StatesGroup):
    """Состояния для удаления модератора."""

    user_id = State()


class AddSchedule(StatesGroup):
    """Состояния для добавления расписания."""

    day = State()
    lessons = State()
