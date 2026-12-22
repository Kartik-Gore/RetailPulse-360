@echo off
cd /d "%~dp0"
node deploy/local.mjs --open
if errorlevel 1 pause
