@echo off
setlocal
cd /d "%~dp0.."
echo === AMW Media Factory: setup ===
where py >nul 2>nul
if errorlevel 1 (
  echo Installing Python 3.12 ...
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  echo Python installed. Close this window and double-click SETUP_WINDOWS.bat again.
  pause & exit /b 0
)
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo Installing FFmpeg ...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  echo FFmpeg installed. Close this window and double-click SETUP_WINDOWS.bat again.
  pause & exit /b 0
)
if not exist .venv\Scripts\python.exe (
  echo Creating the Python environment ...
  py -3.12 -m venv .venv || (echo Python 3.12 not found & pause & exit /b 1)
)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt || (echo Package install failed & pause & exit /b 1)
choice /M "Install 3D picture movement (depth model, about 2 GB download)"
if not errorlevel 2 .venv\Scripts\python.exe -m pip install -r requirements-depth.txt
if not exist local.env .venv\Scripts\python.exe -m studio setup
.venv\Scripts\python.exe -m studio check
echo.
echo Setup finished. Start with START_MEDIA_FACTORY.bat
pause
