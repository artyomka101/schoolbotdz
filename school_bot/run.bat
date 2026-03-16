@echo off
chcp 65001 >nul
cd /d %~dp0

if not exist venv (
    echo Создаю виртуальное окружение...
    python -m venv venv
)

call venv\Scripts\activate

echo Устанавливаю зависимости...
pip install -r requirements.txt

echo Запускаю бота...
python main.py

pause
