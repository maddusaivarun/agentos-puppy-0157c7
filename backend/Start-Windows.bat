@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv || python -m venv .venv || goto fail
)
if not exist ".venv\ready" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
  echo installed > ".venv\ready"
)
".venv\Scripts\python.exe" server.py
pause
exit /b
:fail
echo Please check Python 3.12 and your internet connection.
pause
