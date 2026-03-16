"""Точка входа в приложение."""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.db.models import init_db
from bot.db.queries import get_upcoming_homework
from bot.handlers import admin, homework, schedule, start, subjects
from bot.middlewares.throttling import ThrottlingMiddleware
from config.settings import BOT_TOKEN

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def send_reminders(bot: Bot) -> None:
    """Отправляет напоминания о ДЗ со сроком сдачи завтра."""
    try:
        upcoming = await get_upcoming_homework()
        if not upcoming:
            return

        lines = [
            f"📖 <b>{hw['subject_name']}</b>: {hw['description']} (до {hw['due_date']})"
            for hw in upcoming
        ]
        logger.info("Напоминания: %s заданий со сроком завтра", len(upcoming))
    except Exception as e:
        logger.error("Ошибка при отправке напоминаний: %s", e, exc_info=True)


async def main() -> None:
    """Запускает бота."""
    await init_db()
    logger.info("База данных инициализирована")

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Middleware
    dp.message.middleware(ThrottlingMiddleware(rate_limit=0.7))

    # Роутеры
    dp.include_router(start.router)
    dp.include_router(homework.router)
    dp.include_router(subjects.router)
    dp.include_router(schedule.router)
    dp.include_router(admin.router)

    # Планировщик напоминаний (каждый день в 20:00)
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(send_reminders, "cron", hour=20, minute=0, args=[bot])
    scheduler.start()

    logger.info("Бот запущен")
    try:
        await dp.start_polling(bot, allowed_updates=["message", "callback_query"])
    finally:
        scheduler.shutdown()
        await bot.session.close()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
