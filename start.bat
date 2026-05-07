@echo off
chcp 65001 >nul
title Auto-Mate Server

echo ==============================
echo    Auto-Mate - XPath Trainer
echo ==============================
echo.

:: Install dependencies if needed
pip install -q Flask lxml 2>nul

echo Starting server...
echo.
echo Open in browser: http://127.0.0.1:5000
echo Press Ctrl+C to stop.
echo.

:: Open browser after short delay
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"

:: Start Flask
python app.py
