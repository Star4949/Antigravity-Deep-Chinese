@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Antigravity Deep Chinese Localization - Installer
echo ============================================================
echo.

python localize.py
if errorlevel 1 (
    echo.
    echo Localization failed or was cancelled.
    pause
)
