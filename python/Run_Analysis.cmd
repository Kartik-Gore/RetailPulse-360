@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%runtime%" set "runtime=python"
"%runtime%" analysis.py
if errorlevel 1 goto failed
"%runtime%" verify.py
if errorlevel 1 goto failed
start "" "%~dp0RetailPulse_Report.html"
exit /b 0
:failed
echo Analysis stopped. See the error above and check README.md.
pause
exit /b 1
