@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Antigravity Official English Restore Tool
echo ============================================================
echo.

python restore.py
if errorlevel 1 (
    echo.
    echo Restore failed or was cancelled.
    pause
)
