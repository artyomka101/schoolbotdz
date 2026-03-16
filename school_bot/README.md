# School Homework Bot

Telegram-бот для учёта домашних заданий класса.

## Роли

| Роль | Возможности |
|------|-------------|
| Супер-админ | Всё: ДЗ, предметы, модераторы |
| Модератор | Добавление/удаление ДЗ и предметов |
| Пользователь | Просмотр ДЗ, отметка выполненных |

## Запуск локально

```bash
cd school_bot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # заполни .env
python main.py
```

## Деплой на Ubuntu 24.04

### 1. Установка зависимостей

```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### 2. Клонирование и настройка

```bash
git clone <твой_репозиторий> /opt/school_bot
cd /opt/school_bot/school_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env  # вставь токен и свой ID
```

### 3. Systemd сервис

```bash
sudo nano /etc/systemd/system/school_bot.service
```

Содержимое файла:

```ini
[Unit]
Description=School Homework Telegram Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/school_bot/school_bot
ExecStart=/opt/school_bot/school_bot/venv/bin/python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### 4. Запуск сервиса

```bash
sudo systemctl daemon-reload
sudo systemctl enable school_bot
sudo systemctl start school_bot
sudo systemctl status school_bot
```

### 5. Просмотр логов

```bash
sudo journalctl -u school_bot -f
```
