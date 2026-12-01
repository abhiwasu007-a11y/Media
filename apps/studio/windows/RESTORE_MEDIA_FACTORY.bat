@echo off
cd /d "%~dp0.."
.venv\Scripts\python.exe -m studio stop
set /p SRC=Drag the backup .zip (or the VPS .tar.gz) into this window and press Enter: 
choice /M "Restore over existing data (make a backup first)"
if errorlevel 2 (.venv\Scripts\python.exe -m studio restore %SRC%) else (.venv\Scripts\python.exe -m studio restore %SRC% --force)
pause
