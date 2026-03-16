"""SQL запросы для работы с базой данных."""

from typing import Optional
import aiosqlite
from config.settings import DATABASE_URL, SUPER_ADMIN_ID


# --- Модераторы ---

async def is_moderator(user_id: int) -> bool:
    """Проверяет, является ли пользователь модератором или супер-админом."""
    if user_id == SUPER_ADMIN_ID:
        return True
    async with aiosqlite.connect(DATABASE_URL) as db:
        async with db.execute(
            "SELECT 1 FROM moderators WHERE user_id = ?", (user_id,)
        ) as cursor:
            return await cursor.fetchone() is not None


async def add_moderator(user_id: int, username: Optional[str], name: Optional[str]) -> bool:
    """Добавляет модератора. Возвращает False если уже существует."""
    try:
        async with aiosqlite.connect(DATABASE_URL) as db:
            await db.execute(
                "INSERT INTO moderators (user_id, username, name) VALUES (?, ?, ?)",
                (user_id, username, name),
            )
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def remove_moderator(user_id: int) -> bool:
    """Удаляет модератора. Возвращает False если не найден."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        cursor = await db.execute(
            "DELETE FROM moderators WHERE user_id = ?", (user_id,)
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_moderators() -> list[dict]:
    """Возвращает список всех модераторов."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT user_id, username, name, added_at FROM moderators ORDER BY added_at"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# --- Предметы ---

async def get_subjects() -> list[dict]:
    """Возвращает список всех предметов."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, name FROM subjects ORDER BY name"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def add_subject(name: str) -> bool:
    """Добавляет предмет. Возвращает False если уже существует."""
    try:
        async with aiosqlite.connect(DATABASE_URL) as db:
            await db.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def delete_subject(subject_id: int) -> bool:
    """Удаляет предмет и все его ДЗ."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        cursor = await db.execute(
            "DELETE FROM subjects WHERE id = ?", (subject_id,)
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_subject_by_id(subject_id: int) -> Optional[dict]:
    """Возвращает предмет по ID."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, name FROM subjects WHERE id = ?", (subject_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


# --- Домашние задания ---

async def add_homework(
    subject_id: int,
    description: str,
    due_date: Optional[str],
    created_by: int,
) -> int:
    """Добавляет ДЗ и возвращает его ID."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        cursor = await db.execute(
            """INSERT INTO homework (subject_id, description, due_date, created_by)
               VALUES (?, ?, ?, ?)""",
            (subject_id, description, due_date, created_by),
        )
        await db.commit()
        return cursor.lastrowid


async def get_homework_by_subject(subject_id: int) -> list[dict]:
    """Возвращает все ДЗ по предмету."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT h.id, h.description, h.due_date, h.created_at
               FROM homework h
               WHERE h.subject_id = ?
               ORDER BY h.due_date ASC NULLS LAST, h.created_at ASC""",
            (subject_id,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_all_homework() -> list[dict]:
    """Возвращает все актуальные ДЗ с названием предмета."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT h.id, h.description, h.due_date, s.name as subject_name
               FROM homework h
               JOIN subjects s ON h.subject_id = s.id
               ORDER BY h.due_date ASC NULLS LAST, s.name ASC"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def delete_homework(hw_id: int) -> bool:
    """Удаляет ДЗ по ID."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        cursor = await db.execute(
            "DELETE FROM homework WHERE id = ?", (hw_id,)
        )
        await db.commit()
        return cursor.rowcount > 0


async def get_homework_by_id(hw_id: int) -> Optional[dict]:
    """Возвращает ДЗ по ID."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT h.id, h.description, h.due_date, s.name as subject_name
               FROM homework h JOIN subjects s ON h.subject_id = s.id
               WHERE h.id = ?""",
            (hw_id,),
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


# --- Отметка "сдано" ---

async def mark_done(user_id: int, hw_id: int) -> bool:
    """Отмечает ДЗ как выполненное для пользователя."""
    try:
        async with aiosqlite.connect(DATABASE_URL) as db:
            await db.execute(
                "INSERT INTO homework_done (user_id, homework_id) VALUES (?, ?)",
                (user_id, hw_id),
            )
            await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def unmark_done(user_id: int, hw_id: int) -> None:
    """Снимает отметку 'сдано' для пользователя."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        await db.execute(
            "DELETE FROM homework_done WHERE user_id = ? AND homework_id = ?",
            (user_id, hw_id),
        )
        await db.commit()


async def get_done_ids(user_id: int) -> set[int]:
    """Возвращает множество ID выполненных ДЗ для пользователя."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        async with db.execute(
            "SELECT homework_id FROM homework_done WHERE user_id = ?", (user_id,)
        ) as cursor:
            rows = await cursor.fetchall()
            return {row[0] for row in rows}


async def get_my_done_homework(user_id: int) -> list[dict]:
    """Возвращает список выполненных ДЗ пользователя с деталями."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT h.id, h.description, h.due_date, s.name as subject_name
               FROM homework_done hd
               JOIN homework h ON hd.homework_id = h.id
               JOIN subjects s ON h.subject_id = s.id
               WHERE hd.user_id = ?
               ORDER BY s.name ASC""",
            (user_id,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_upcoming_homework() -> list[dict]:
    """Возвращает ДЗ со сроком сдачи завтра (для напоминаний)."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT h.id, h.description, h.due_date, s.name as subject_name
               FROM homework h
               JOIN subjects s ON h.subject_id = s.id
               WHERE h.due_date = date('now', '+1 day')"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# --- Расписание ---

async def get_schedule() -> list[dict]:
    """Возвращает всё расписание."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT id, day, lessons FROM schedule ORDER BY id"
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def set_schedule_day(day: str, lessons: str) -> None:
    """Устанавливает расписание на день (создаёт или обновляет)."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        existing = await db.execute(
            "SELECT id FROM schedule WHERE day = ?", (day,)
        )
        row = await existing.fetchone()
        if row:
            await db.execute(
                "UPDATE schedule SET lessons = ?, updated_at = CURRENT_TIMESTAMP WHERE day = ?",
                (lessons, day),
            )
        else:
            await db.execute(
                "INSERT INTO schedule (day, lessons) VALUES (?, ?)",
                (day, lessons),
            )
        await db.commit()


async def delete_schedule_day(day: str) -> bool:
    """Удаляет расписание на день."""
    async with aiosqlite.connect(DATABASE_URL) as db:
        cursor = await db.execute(
            "DELETE FROM schedule WHERE day = ?", (day,)
        )
        await db.commit()
        return cursor.rowcount > 0
