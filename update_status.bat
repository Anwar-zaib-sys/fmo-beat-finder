@echo off
cd /d "%~dp0"
if "%~1"=="" (
    python -B docs\update_status.py --delete
) else (
    python -B docs\update_status.py --delete "%~1"
)
if errorlevel 1 (
    echo.
    echo Failed to update status.json.
    pause
    exit /b 1
)
echo.
echo Done! Push to GitHub to update GitHub Pages.
pause
