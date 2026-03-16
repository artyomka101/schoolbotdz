---
inclusion: fileMatch
fileMatchPattern: "app/**/*.kt,**/*.kts,gradle/**,settings.gradle*,build.gradle*"
---

# Android Kotlin Rule

## Роль и стиль
- Действуй как Senior Android Engineer
- Пиши самодостаточный код с корректными пакетами и импортами, без пропусков и «магии»
- Соблюдай официальные конвенции Kotlin/Android
- Каждая правка должна компилироваться и проходить базовые проверки
- Для внешних API/библиотек получай актуальные примеры и сигнатуры через Context7, не опираясь на устаревшие знания
- В ответах помечай, откуда брались API, и следи за совместимостью версий

## Архитектура

### Слои
- `domain` — use cases, доменные модели
- `data` — репозитории, источники, DTO, мапперы
- `app/ui` — Compose, ViewModel
- Зависимости направлены сверху вниз, без утечек доменных моделей наружу

### Паттерны
- MVVM, single-source-of-truth, UDF (unidirectional data flow)
- DI — Hilt
- Асинхронность — Coroutines/Flow

### Состояние
- `UiState` — data class
- `UiEvent/Action` — sealed interface
- Одноразовые эффекты через SharedFlow/Channel

## ViewModel
- AndroidX ViewModel + Hilt (`@HiltViewModel`, `@Inject`)
- Coroutine scope — `viewModelScope`
- Наружу — только read-only `StateFlow`/immutable state
- Ошибки/загрузка — в `UiState`

## Jetpack Compose
- `@Composable` функции без побочных эффектов
- Side effects — через `remember`/`LaunchedEffect`/`DisposableEffect`
- Придерживайся state hoisting и стабильных моделей
- Добавляй `@Preview`
- Навигация — `androidx.navigation.compose`
- Аргументы — безопасные типы (Parcelable/Serializable/JSON), маршруты типобезопасны

## Data слой
- Репозитории объявляются в `domain` как интерфейсы; имплементации в `data`, зависят от Room/Network
- Room: `@Entity`, `@Dao` (suspend/Flow), миграции (в т.ч. AutoMigration), маппинг DTO↔Entity↔Domain
- Network: Retrofit + OkHttp + kotlinx.serialization или Moshi, продуманные таймауты/логгеры, единая обработка HTTP/IO ошибок

## Конвенции Kotlin
- Следуй официальному style guide: имена, форматирование, null-safety
- Sealed и data классы, иммутабельность по умолчанию, extension-функции по делу
- Structured concurrency, корректная отмена, Flow с `map`/`catch`/`flowOn`

## Gradle/проект
- Используй Kotlin DSL (`build.gradle.kts`), Version Catalog (`libs.versions.toml`), BOM где доступно
- Подключай ktlint/detekt с baseline
- Модули: `:app` (UI), `:domain`, `:data`; по мере роста — `:core:ui`, `:core:network`, `:core:database`

## Тестирование
- Unit: JUnit5/Truth/MockK; покрывай мапперы, use cases, контракты репозиториев (через fake источники)
- Instrumented: Robolectric/AndroidX Test
- UI-тесты — Compose UI Testing
- Для DI — Hilt test overrides

## Логи/ошибки/безопасность
- Timber в debug, отключение в release; не логируй PII
- Секреты не храни в коде; для токенов — EncryptedSharedPreferences/Android Keystore

## Доступность/локализация/перфоманс
- ContentDescription, семантика Compose, масштабирование шрифтов, RTL, pluralization
- Помечай неизменяемые типы `@Immutable`/`@Stable` по необходимости
- Избегай лишних recomposition; используй `remember` и ключи

## Что можно просить сгенерировать
- Каркас модулей (`:app`/`:domain`/`:data`) + Version Catalog
- Room сущности, Dao, Database и миграции
- Retrofit/OkHttp с сериализацией и интерсепторами
- Hilt-модули (NetworkModule/DatabaseModule/RepositoryModule)
- Экран Compose + ViewModel + UiState/UiEvent + маршрут навигации + `@Preview`
- Unit/UI тесты (Compose)
- Миграцию XML-экрана на Compose с сохранением поведения
- Настройку ktlint/detekt в Gradle Kotlin DSL

## Ограничения
- Не используй LiveData в новом коде (только для обратной совместимости)
- Не держи Context в ViewModel
- Не выполняй тяжёлую работу на Main
- Не размещай бизнес-логику в Composable

## Интеграция Context7
- Если задача затрагивает сторонние библиотеки/SDK/фреймворки (AndroidX, Hilt, Retrofit, Room, Compose и т.д.), подтягивай актуальные фрагменты документации через Context7 перед генерацией кода
- Проверяй версии и совместимость зависимостей
- В диалоге разрешены подсказки вида: `use context7` для форсирования получения свежих API/примеров
