"""Конфигурация приложения."""

import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
SUPER_ADMIN_ID: int = int(os.getenv("SUPER_ADMIN_ID", "0"))
DATABASE_URL: str = os.getenv("DATABASE_URL", "bot.db")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не задан в .env файле")

if not SUPER_ADMIN_ID:
    raise ValueError("SUPER_ADMIN_ID не задан в .env файле")
