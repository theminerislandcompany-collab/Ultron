@echo off
setlocal
cd /d "%~dp0" || exit /b 1
py -3 -c "import sys;sys.exit(sys.version_info<(3,11))" >nul 2>&1
if not errorlevel 1 (
  py -3 ultron.py
  goto end
)
python -c "import sys;sys.exit(sys.version_info<(3,11))" >nul 2>&1
if not errorlevel 1 (
  python ultron.py
  goto end
)
echo Python 3.11 or newer was not found. Opening the local dashboard only.
start "" "%~dp0index.html"
exit /b 0
:end
if errorlevel 1 pause
