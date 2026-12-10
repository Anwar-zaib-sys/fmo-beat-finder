@echo off
setlocal
cd /d "%~dp0"

if "%~1"=="" (
    python -B docs\update_status.py --delete
) else (
    python -B docs\update_status.py --delete "%~1"
)
if errorlevel 1 (
    echo.
    echo Failed to update status.json. Git push skipped.
    pause
    exit /b 1
)

for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd'"`) do set "TODAY=%%i"

echo.
echo Pushing updates to GitHub...
git add .
git diff --cached --quiet
if not errorlevel 1 (
    echo No changes to commit.
    pause
    exit /b 0
)

git commit -m "daily update - %TODAY%"
if errorlevel 1 (
    echo.
    echo Git commit failed.
    pause
    exit /b 1
)

git push
if errorlevel 1 (
    echo.
    echo Git push failed. Check your internet connection or Git credentials.
    pause
    exit /b 1
)

echo.
echo Done! status.json updated, Excel deleted, and pushed to GitHub Pages.
pause
