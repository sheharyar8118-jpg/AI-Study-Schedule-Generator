@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.10 or newer first.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -m venv .venv
)
call ".venv\Scripts\activate.bat"
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install requirements. Check your internet connection and Python installation.
  pause
  exit /b 1
)
py app.py
pause
