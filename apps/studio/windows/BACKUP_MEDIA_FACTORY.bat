@echo off
cd /d "%~dp0.."
echo Backup of the whole data folder (keys included: keep the zip private).
.venv\Scripts\python.exe -m studio backup %1 || (echo Backup failed & pause & exit /b 1)
echo Copy the newest zip and its .sha256 file from the BACKUPS folder to an external drive.
pause
