@echo off
setlocal
cd /d "%~dp0"
title Bartender AI
if not exist ".venv\Scripts\python.exe" (
  call Setup.bat
  if errorlevel 1 exit /b 1
)
".venv\Scripts\python.exe" scripts\start_bar.py
if errorlevel 1 pause
