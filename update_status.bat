@echo off
cd /d "%~dp0"
if "%~1"=="" (
    python update_status.py --delete
) else (
    python update_status.py --delete "%~1"
)
if errorlevel 1 (
    echo.
    echo Failed to update status.json.
    pause
    exit /b 1
)
echo.
echo Done! Upload status.json to GitHub Pages.
pause
