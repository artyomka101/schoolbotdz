# Правила для Разработки Telegram-Ботов (2025)

## Общие Принципы Безопасности
- НЕ удаляй и НЕ ломай существующий работающий код
- НЕ изменяй текущую логику без крайней необходимости
- Вноси только минимальные, безопасные изменения
- Всегда показывай diff перед применением изменений
- Вноси изменения только в контексте текущего запроса

## Архитектура Telegram-Бота

### Структура Проекта
```
telegram_bot/
├── bot/
│   ├── handlers/         # Обработчики команд и сообщений
│   │   ├── __init__.py
│   │   ├── start.py      # /start, /help команды
│   │   ├── user.py       # Пользовательские действия
│   │   └── admin.py      # Админ-панель
│   ├── keyboards/        # Клавиатуры и inline-кнопки
│   │   ├── __init__.py
│   │   ├── reply.py      # ReplyKeyboard
│   │   └── inline.py     # InlineKeyboard
│   ├── middlewares/      # Middleware для обработки
│   │   ├── __init__.py
│   │   ├── throttling.py # Rate limiting
│   │   └── auth.py       # Проверка прав доступа
│   ├── filters/          # Пользовательские фильтры
│   ├── states/           # FSM состояния
│   ├── utils/            # Вспомогательные функции
│   └── db/               # Работа с базой данных
│       ├── __init__.py
│       ├── models.py     # Модели данных
│       └── queries.py    # SQL/ORM запросы
├── config/
│   ├── __init__.py
│   └── settings.py       # Конфигурация
├── data/                 # Статические данные
├── locales/              # Переводы (i18n)
├── tests/                # Тесты
├── .env                  # Переменные окружения
├── requirements.txt
├── docker-compose.yml
└── main.py               # Точка входа
```

### Выбор Библиотеки
- aiogram 3.x — современная асинхронная библиотека с Router-based архитектурой
- python-telegram-bot — альтернатива с широким сообществом
- Всегда используй последнюю стабильную версию библиотеки
- Указывай версию явно в requirements.txt

## Стиль Кода
- Все комментарии, docstrings и сообщения пользователям на русском языке
- Имена переменных и функций на английском языке с понятной семантикой
- Используй строгую типизацию везде: возвращаемые значения функций, переменные
- Следуй PEP 8 для Python кода
- Максимальная длина строки: 88 символов (Black formatter)
- Предпочитай функциональное программирование
- Используй классы только для коннекторов к внешним системам (БД, API)
- Следуй принципам DRY, KISS и YAGNI
- Пиши чистые функции: изменяй только возвращаемые значения, никогда не мутируй входные параметры
- Избегай нетипизированных переменных и generic-типов (any, unknown)

## Асинхронное Программирование
- Все обработчики команд и сообщений должны быть асинхронными (async/await)
- Используй aiohttp для HTTP-запросов, не requests
- Применяй asyncio.gather() для параллельного выполнения независимых задач
- Используй асинхронные драйверы для БД: asyncpg, motor, aiosqlite
- Избегай блокирующих операций в обработчиках

## Обработчики (Handlers)

### Структура Обработчика
```python
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import logging

logger = logging.getLogger(__name__)
router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Обработчик команды /start.

    Отправляет приветственное сообщение новому пользователю.
    """
    try:
        user_id = message.from_user.id
        username = message.from_user.username or "пользователь"
        await message.answer(
            f"👋 Привет, {username}!\n\n"
            f"Я помогу тебе с...\n\n"
            f"Твой ID: {user_id}"
        )
        logger.info(f"Пользователь {user_id} ({username}) запустил бота")
    except Exception as e:
        logger.error(f"Ошибка в cmd_start: {e}", exc_info=True)
        await message.answer("⚠️ Произошла ошибка. Пожалуйста, попробуйте позже.")
```

### Правила для Обработчиков
- Каждый обработчик должен иметь docstring на русском
- Всегда оборачивай код в try/except для перехвата ошибок
- Логируй все важные действия и ошибки
- Отправляй пользователю понятные сообщения об ошибках на русском
- Используй Router для группировки обработчиков по функционалу
- Применяй фильтры (Command, F.text, StateFilter) для точной маршрутизации
- Разделяй обработчики команд по отдельным модулям
- Используй ConversationHandler для многошаговых диалогов
- Добавляй обработку CallbackQuery для inline-кнопок

## Клавиатуры

### Reply Keyboard
```python
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Создаёт основное меню с кнопками."""
    keyboard = [
        [KeyboardButton(text="📝 Создать заявку")],
        [KeyboardButton(text="📋 Мои заявки"), KeyboardButton(text="⚙️ Настройки")],
        [KeyboardButton(text="ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
```

### Inline Keyboard
```python
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_confirm_keyboard(action: str) -> InlineKeyboardMarkup:
    """Создаёт клавиатуру подтверждения действия."""
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да", callback_data=f"confirm_{action}")
    builder.button(text="❌ Нет", callback_data=f"cancel_{action}")
    builder.adjust(2)
    return builder.as_markup()
```

### Правила для Клавиатур
- Используй emoji для визуальной привлекательности
- Группируй связанные кнопки в одном ряду
- Ограничивай количество кнопок: максимум 3-4 в ряду
- Callback data должны быть информативными и уникальными
- Добавляй кнопку "Назад" или "Отмена" в сложных меню

## Конечные Автоматы (FSM)

```python
from aiogram.fsm.state import State, StatesGroup

class RegistrationForm(StatesGroup):
    """Состояния для процесса регистрации."""
    name = State()
    age = State()
    email = State()
```

### Правила для FSM
- Используй FSM для многошаговых диалогов и форм
- Всегда очищай состояние после завершения: `await state.clear()`
- Сохраняй промежуточные данные через `state.update_data()`
- Добавляй возможность отмены на любом этапе
- Устанавливай таймауты для состояний, если необходимо

## Middleware и Фильтры

### Rate Limiting (Throttling)
```python
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message
import time

class ThrottlingMiddleware(BaseMiddleware):
    """Middleware для предотвращения спама."""

    def __init__(self, rate_limit: float = 0.5):
        self.rate_limit = rate_limit
        self.user_timestamps: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        current_time = time.time()
        if user_id in self.user_timestamps:
            if current_time - self.user_timestamps[user_id] < self.rate_limit:
                await event.answer("⏳ Слишком частые запросы. Подождите немного.")
                return
        self.user_timestamps[user_id] = current_time
        return await handler(event, data)
```

### Правила для Middleware
- Используй middleware для сквозной функциональности (логирование, аутентификация, rate limiting)
- Применяй на уровне Router или всего Dispatcher
- Всегда возвращай результат вызова следующего handler

## Работа с Базой Данных

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
engine = create_async_engine("sqlite+aiosqlite:///bot.db", echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session() -> AsyncSession:
    """Создаёт новую сессию БД."""
    async with async_session() as session:
        yield session
```

### Правила для БД
- Используй асинхронные драйверы и ORM (SQLAlchemy 2.0+, Tortoise ORM)
- Применяй connection pooling для оптимизации
- Закрывай сессии после использования через context manager
- Используй транзакции для связанных операций
- Индексируй часто запрашиваемые поля (user_id, chat_id)

## Обработка Ошибок
- Всегда выбрасывай ошибки явно, никогда не игнорируй их молча
- Используй специфичные типы исключений
- Логируй все ошибки с полным контекстом через logging
- Отправляй пользователям понятные сообщения об ошибках на русском
- НЕ показывай техническую информацию пользователям
- Настрой отправку критических ошибок админам через Telegram
- НИКАКИХ FALLBACK-ов: никогда не маскируй ошибки через fallback-механизмы
- Прозрачная отладка: когда что-то падает, покажи точно что и почему
- Исправляй причины, а не симптомы

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

## Конфигурация и Секреты

### .env файл
```
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
DATABASE_URL=sqlite+aiosqlite:///bot.db
REDIS_URL=redis://localhost:6379
```

### Загрузка конфигурации
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Настройки приложения."""
    bot_token: str
    admin_ids: list[int]
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()
```

### Правила для Конфигурации
- Все секреты храни в .env файле
- Используй pydantic-settings или python-dotenv для загрузки
- Никогда не коммить .env в репозиторий
- Добавь .env в .gitignore
- Валидируй конфигурацию при старте приложения

## Безопасность
- Валидируй все пользовательские входные данные
- Используй whitelist для admin_ids
- Применяй rate limiting для всех обработчиков
- Sanitize данные перед записью в БД
- Проверяй права доступа перед выполнением критических операций
- Логируй подозрительную активность
- Используй HTTPS для webhook (в production)

## Качество Кода
- Всегда соблюдай правила линтинга
- НЕ добавляй новые ошибки линтинга
- Форматируй код согласно существующим настройкам линтинга и Black
- НЕ добавляй и НЕ удаляй пустые строки без необходимости
- НЕ изменяй существующие отступы или индентацию без требования линтера
- Избегай косметических изменений, если они не запрошены явно

## Работа с Зависимостями
- Используй виртуальные окружения (venv) для каждого проекта
- Храни зависимости в requirements.txt с закрепленными версиями
- Устанавливай зависимости в виртуальные окружения, не глобально
- Обновляй requirements.txt при добавлении новых зависимостей

## Тестирование
- Покрывай тестами критические функции (работа с API, БД, бизнес-логика)
- Используй pytest для написания тестов
- Применяй pytest-asyncio для асинхронных тестов
- Мокируй внешние зависимости (БД, API)
- Тестируй обработчики, middleware, фильтры отдельно
- Используй unittest.mock для мокирования внешних зависимостей

## Деплой и Production
- Используй Docker для контейнеризации
- Применяй webhook вместо polling в production
- Настрой мониторинг и алерты
- Используй Redis для хранения состояний FSM
- Настрой логирование в файлы или внешние системы
- Применяй graceful shutdown для корректного завершения
- Используй systemd или supervisor для автозапуска

## Работа с Терминалом
- Используй `date` для задач, связанных с датами
- Всегда используй неинтерактивный git diff: `git --no-pager diff` или `git diff | cat`
- Предпочитай неинтерактивные команды с флагами вместо интерактивных

## Планирование Изменений
- Создавай планы фич в tmp директории как markdown-файлы
- Включай: текущее состояние, финальное состояние, файлы для изменения, чек-лист задач
- Держи планы минималистичными — только необходимые изменения

## Работа с Репозиторием
- Читай README.md, если нет .cursor/rules/ файлов
- Суммаризируй проект перед работой с ним
- Уважай существующий стиль кода и паттерны
- Предлагай только минимальные изменения, связанные с текущим диалогом
- Изменяй как можно меньше строк, решая проблему
- Фокусируйся только на том, что запросил пользователь — никаких дополнительных улучшений

## Ясность и Читаемость
- Комментируй новую логику кратко, если она не самоочевидна
- Имена функций и переменных должны быть описательными и читаемыми
- Используй описательные имена переменных на английском языке
- Все функции и классы должны иметь docstrings в формате Google Style

## Документация
- Документируй все обработчики, функции и классы
- Создай README.md с инструкциями по запуску
- Добавь примеры использования команд
- Описывай архитектурные решения в комментариях
- Веди CHANGELOG.md для отслеживания изменений

## Telegram Bot Специфика
- Разделяй обработчики команд по отдельным модулям
- Используй ConversationHandler для многошаговых диалогов
- Добавляй обработку CallbackQuery для inline-кнопок
- Всегда обрабатывай исключения в handlers, чтобы бот не падал
- Для Telegram-ботов применяй библиотеки: python-telegram-bot или aiogram
