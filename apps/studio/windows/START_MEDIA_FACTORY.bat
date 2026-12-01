@echo off
cd /d "%~dp0.."
if not exist .venv\Scripts\pythonw.exe (echo Run SETUP_WINDOWS.bat first & pause & exit /b 1)
set PORT=8080
for /f "tokens=2 delims==" %%p in ('findstr /b "AMW_INTERNAL_PORT=" local.env') do set PORT=%%p
start "" .venv\Scripts\pythonw.exe -m studio serve
echo Starting ... the dashboard opens in your browser (user: owner).
timeout /t 6 /nobreak >nul
start "" http://127.0.0.1:%PORT%/
