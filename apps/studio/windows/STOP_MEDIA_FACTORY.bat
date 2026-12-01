@echo off
cd /d "%~dp0.."
.venv\Scripts\python.exe -m studio stop
echo Interrupted jobs continue automatically on the next start.
pause
