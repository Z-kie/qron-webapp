@echo off
title QRON Telegram Bot v3.0 - With Web App
color 0D

echo.
echo ================================================================
echo       QRON TELEGRAM BOT v3.0 - WITH WEB APP
echo ================================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    pause
    exit
)

REM Install dependencies
echo [*] Installing dependencies...
pip install python-telegram-bot --quiet --disable-pip-version-check

REM Create directories
if not exist "bot_data" mkdir bot_data
if not exist "webapp" mkdir webapp
if not exist "webapp\samples" mkdir webapp\samples

REM Copy webapp files if not present
if not exist "webapp\index.html" (
    echo [*] Setting up Web App...
    copy index.html webapp\ >nul 2>&1
    xcopy samples webapp\samples\ /E /I /Y >nul 2>&1
)

echo.
echo ================================================================
echo                    IMPORTANT SETUP
echo ================================================================
echo.
echo  Before running, you need to deploy the Web App:
echo.
echo  1. Upload 'index.html' + 'samples/' to:
echo     - GitHub Pages (free)
echo     - Vercel (free)  
echo     - Netlify (free)
echo.
echo  2. Get your HTTPS URL
echo.
echo  3. Edit qron_telegram_bot_v3.py:
echo     WEBAPP_URL = "https://your-url-here"
echo     SERVE_LOCAL_WEBAPP = False
echo.
echo  See README.md for detailed instructions!
echo.
echo ================================================================
echo.
pause

echo.
echo [*] Starting bot...
echo.

python qron_telegram_bot_v3.py

pause
