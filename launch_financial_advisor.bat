@echo off
setlocal

cd /d "%~dp0"

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python financial_advisor_gui.py

if errorlevel 1 (
    echo.
    echo The application exited with an error.
    pause
)
