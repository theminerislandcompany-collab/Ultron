@echo off
setlocal
echo Close Ultron before removing its program files. Browser data will remain.
choice /m "Uninstall Ultron Preview"
if errorlevel 2 exit /b
set "app=%LOCALAPPDATA%\UltronPreview"
for %%F in (Start.cmd ultron.py index.html) do if exist "%app%\%%F" del /q "%app%\%%F"
rmdir "%app%" 2>nul
del /q "%~dp0Ultron Preview.cmd"
del /q "%~f0"
