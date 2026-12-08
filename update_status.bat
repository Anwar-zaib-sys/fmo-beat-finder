@echo off
cd /d "%~dp0"
python update_status.py %1
echo.
echo Done! Upload status.json to GitHub Pages.
pause
