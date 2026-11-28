@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First install Python and dependencies using OPEN-AND-EDIT.md.
  pause
  exit /b 1
)
echo Stop EmpowerEd Edge before setting up the teacher password.
".venv\Scripts\python.exe" manage.py setup-admin
pause
