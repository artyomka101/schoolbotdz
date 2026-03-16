"""Middleware для защиты от спама."""

import time
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message


class ThrottlingMiddleware(BaseMiddleware):
    """Ограничивает частоту запросов от одного пользователя."""

    def __init__(self, rate_limit: float = 0.7) -> None:
        """Args:
            rate_limit: Минимальный интервал между запросами в секундах.
        """
        self.rate_limit = rate_limit
        self.user_timestamps: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        """Проверяет частоту запросов и блокирует спам."""
        if not hasattr(event, "from_user") or event.from_user is None:
            return await handler(event, data)

        user_id = event.from_user.id
        current_time = time.time()

        if user_id in self.user_timestamps:
            if current_time - self.user_timestamps[user_id] < self.rate_limit:
                await event.answer("⏳ Не так быстро, подожди немного.")
                return

        self.user_timestamps[user_id] = current_time
        return await handler(event, data)
