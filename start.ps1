# FRIDAY AI - One-Click PowerShell Launcher
Write-Host "`n=======================================================" -ForegroundColor Cyan
Write-Host "  FRIDAY AI - RENEWED OPEN-SOURCE ASSISTANT" -ForegroundColor Cyan
Write-Host "=======================================================`n" -ForegroundColor Cyan

# Check if virtual environment exists (supports both venv and pyenv)
$VENV_DIR = if (Test-Path ".\venv\Scripts\python.exe") { ".\venv" } elseif (Test-Path ".\pyenv\Scripts\python.exe") { ".\pyenv" } else { $null }

if (-not $VENV_DIR) {
    Write-Host "[!] Virtual environment not found. Creating 'venv'..." -ForegroundColor Yellow
    python -m venv venv
    $VENV_DIR = ".\venv"
    & "$VENV_DIR\Scripts\python.exe" -m pip install --upgrade pip
    & "$VENV_DIR\Scripts\python.exe" -m pip install -r requirements.txt
}

# Run the FastAPI Web Dashboard & WebSocket Server (passes custom arguments if provided)
Write-Host "[+] Activating $VENV_DIR & Launching FRIDAY..." -ForegroundColor Green
if ($args.Count -gt 0) {
    & "$VENV_DIR\Scripts\python.exe" .\main.py $args
} else {
    & "$VENV_DIR\Scripts\python.exe" .\main.py -w
}
