@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First install Python and dependencies using OPEN-AND-EDIT.md.
  pause
  exit /b 1
)
echo EmpowerEd Edge is starting. Keep this window open while you use it.
echo To stop the local server, press Ctrl+C in this window.
".venv\Scripts\python.exe" manage.py serve --open
pause
