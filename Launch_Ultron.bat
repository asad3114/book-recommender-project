@echo off
timeout /t 10 /nobreak >nul
cd /d "%~dp0"
start "" ".venv\Scripts\pythonw.exe" ultron.py
