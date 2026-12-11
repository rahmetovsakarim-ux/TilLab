@echo off
cd /d "%~dp0"
py -3.11 --version || (echo Install Python 3.11 first. & pause & exit /b 1)
py -3.11 -m venv .venv || (pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r requirements.txt || (echo Dependencies failed. Check internet. & pause & exit /b 1)
.venv\Scripts\python.exe -c "from backend.store import init; init()" || (pause & exit /b 1)
echo Installed. Run start.bat.
pause
