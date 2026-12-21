@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%runtime%" set "runtime=python"
"%runtime%" build.py
if errorlevel 1 goto failed
"%runtime%" report.py
if errorlevel 1 goto failed
start "" "%~dp0SQL_Report.html"
exit /b 0
:failed
echo Check the message above and read README.md.
pause
exit /b 1
