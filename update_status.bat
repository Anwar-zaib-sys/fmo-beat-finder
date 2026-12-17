@echo off
setlocal
cd /d "%~dp0"

echo === FMO pending beats update ===
echo Excel beats = PENDING, all other beats = DONE
echo.

python -c "import openpyxl" >nul 2>&1
if errorlevel 1 (
    echo Installing openpyxl...
    python -m pip install openpyxl
)

if "%~1"==""  (
    python -B docs\update_status.py --delete
) else (
    python -B docs\update_status.py --delete "%~1"
)
if errorlevel 1 (
    echo.
    echo Failed to update status.json. Nothing was pushed. Excel file kept.
    pause
    exit /b 1
)

for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd HH:mm'"`) do set "NOW=%%i"

echo.
echo Pushing updates to GitHub...
git add docs/status.json
git diff --cached --quiet
if not errorlevel 1 (
    echo No changes to commit - GitHub already has this data.
    pause
    exit /b 0
)

git commit -m "daily update - %NOW%"
if errorlevel 1 (
    echo.
    echo Git commit failed.
    pause
    exit /b 1
)

git push
if errorlevel 1 (
    echo Push rejected - syncing with GitHub and retrying...
    git pull --rebase --autostash
    git push
    if errorlevel 1 (
        echo.
        echo Git push failed. Check your internet connection or Git credentials.
        pause
        exit /b 1
    )
)

echo.
echo Done! status.json updated, Excel deleted, and pushed to GitHub Pages.
pause
