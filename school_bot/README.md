# School Homework Bot

Telegram-бот для учёта домашних заданий класса.

## Роли

| Роль | Возможности |
|------|-------------|
| Супер-админ | Всё: ДЗ, предметы, модераторы, расписание |
| Модератор | Добавление/удаление ДЗ, предметов, расписания |
| Пользователь | Просмотр ДЗ, расписания, отметка выполненных |

## Деплой на Ubuntu 24.04

### 1. Установка зависимостей

```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### 2. Клонирование репозитория

```bash
git clone https://github.com/artyomka101/schoolbotdz.git /opt/schoolbot
```

### 3. Настройка окружения

```bash
cd /opt/schoolbot/school_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
```

В файле `.env` заполни:
```
BOT_TOKEN=твой_токен
SUPER_ADMIN_ID=твой_telegram_id
DATABASE_URL=bot.db
```

### 4. Systemd сервис

```bash
sudo nano /etc/systemd/system/school_bot.service
```

Вставь содержимое:

```ini
[Unit]
Description=School Homework Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/schoolbot/school_bot
ExecStart=/opt/schoolbot/school_bot/venv/bin/python main.py
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

### 5. Запуск

```bash
sudo systemctl daemon-reload
sudo systemctl enable school_bot
sudo systemctl start school_bot
sudo systemctl status school_bot
```

### 6. Просмотр логов

```bash
sudo journalctl -u school_bot -f
```

### 7. Обновление бота (после изменений в коде)

```bash
cd /opt/schoolbot
git pull
sudo systemctl restart school_bot
```
