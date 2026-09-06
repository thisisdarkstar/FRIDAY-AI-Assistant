# FRIDAY AI - One-Click PowerShell Launcher
Write-Host "`n=======================================================" -ForegroundColor Cyan
Write-Host "  FRIDAY AI - RENEWED OPEN-SOURCE ASSISTANT" -ForegroundColor Cyan
Write-Host "=======================================================`n" -ForegroundColor Cyan

# Check if pyenv virtual environment exists
if (-not (Test-Path ".\pyenv\Scripts\python.exe")) {
    Write-Host "[!] Virtual environment 'pyenv' not found. Creating..." -ForegroundColor Yellow
    python -m venv pyenv
    .\pyenv\Scripts\python.exe -m pip install --upgrade pip
    .\pyenv\Scripts\python.exe -m pip install -r requirements.txt
}

# Run the FastAPI Web Dashboard & WebSocket Server
Write-Host "[+] Activating pyenv & Launching FRIDAY..." -ForegroundColor Green
.\pyenv\Scripts\python.exe .\main.py -w
