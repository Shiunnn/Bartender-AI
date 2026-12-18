@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -c "import sys;sys.exit(sys.version_info[:2] != (3,11))"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
if not exist ".env" copy /y ".env.example" ".env" >nul
if not exist ".env" goto fail
echo Setup complete. Optional: add your iAI key in .env for AI features.
exit /b 0
:fail
echo Setup failed. Check Python 3.11, the py launcher and your connection.
pause
exit /b 1
