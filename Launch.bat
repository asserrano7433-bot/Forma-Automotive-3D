@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe powershell -ExecutionPolicy Bypass -File install.ps1
.venv\Scripts\python.exe -m visual
pause
