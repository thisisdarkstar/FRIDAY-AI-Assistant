@echo off
title FRIDAY AI Assistant
echo =======================================================
echo   FRIDAY AI - RENEWED OPEN-SOURCE ASSISTANT
echo =======================================================
echo.

if not exist pyenv\Scripts\python.exe (
    echo [!] Creating pyenv virtual environment...
    python -m venv pyenv
    pyenv\Scripts\python.exe -m pip install --upgrade pip
    pyenv\Scripts\python.exe -m pip install -r requirements.txt
)

echo [+] Launching FRIDAY Dashboard...
pyenv\Scripts\python.exe main.py -w
pause
