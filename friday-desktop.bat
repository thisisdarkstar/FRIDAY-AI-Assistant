@echo off
title FRIDAY AI - Desktop Mode

echo ================================================
echo FRIDAY AI - Desktop Mode
echo ================================================
echo.

REM Start Flask server in background
echo [1/2] Starting Flask server...
start /B cmd /c "cd /d %CD% && python main.py -w"

REM Wait for server to start
timeout /t 4 /nobreak > NUL

REM Open Chrome in app mode (frameless, no tabs)
echo [2/2] Opening FRIDAY desktop window...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --app=http://localhost:5173 --new-window --disable-gpu --no-sandbox --disable-extensions --disable-plugins --disable-popup-blocking --start-maximized

echo.
echo FRIDAY desktop should now be open!
echo Close the browser window to exit.
echo.
echo Press any key to stop the server...
pause > nul

REM Kill the flask server
taskkill /F /IM python.exe 2>nul
echo Server stopped.