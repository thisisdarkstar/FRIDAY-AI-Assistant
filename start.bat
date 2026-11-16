@echo off
title FRIDAY AI Assistant
echo =======================================================
echo   FRIDAY AI - RENEWED OPEN-SOURCE ASSISTANT
echo =======================================================
echo.

set "VENV_DIR="
if exist venv\Scripts\python.exe set "VENV_DIR=venv"
if not defined VENV_DIR if exist pyenv\Scripts\python.exe set "VENV_DIR=pyenv"

if not defined VENV_DIR (
    echo [!] Creating virtual environment 'venv'...
    python -m venv venv
    set "VENV_DIR=venv"
    %VENV_DIR%\Scripts\python.exe -m pip install --upgrade pip
    %VENV_DIR%\Scripts\python.exe -m pip install -r requirements.txt
)

echo [+] Launching FRIDAY Dashboard with %VENV_DIR%...
if not "%~1"=="" (
    %VENV_DIR%\Scripts\python.exe main.py %*
) else (
    %VENV_DIR%\Scripts\python.exe main.py -w
)
pause
