@echo off
echo.
echo ============================================
echo     QRON TELEGRAM BOT - STARTING
echo ============================================
echo.

REM Check if python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python from python.org
    pause
    exit
)

REM Install dependencies if needed
echo Installing dependencies...
pip install python-telegram-bot --quiet

REM Create samples folder if it doesn't exist
if not exist "samples" mkdir samples

echo.
echo ============================================
echo     BOT IS STARTING...
echo ============================================
echo.
echo Your bot will be live at: https://t.me/your_bot_username
echo.
echo Press Ctrl+C to stop the bot
echo.

python qron_telegram_bot_READY.py

pause
