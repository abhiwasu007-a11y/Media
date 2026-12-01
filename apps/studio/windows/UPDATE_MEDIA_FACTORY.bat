@echo off
cd /d "%~dp0.."
.venv\Scripts\python.exe -m studio stop
git pull --ff-only || (echo Update failed: local changes or no network & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m studio check
echo Updated. Start again with START_MEDIA_FACTORY.bat
pause
