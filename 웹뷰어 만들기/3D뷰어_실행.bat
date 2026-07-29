@echo off
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 (
    start "3D Viewer Server" /min py -u server.py --no-browser
    timeout /t 2 /nobreak >nul
    start "" "http://127.0.0.1:8000/"
    exit /b 0
)

where python >nul 2>nul
if not errorlevel 1 (
    start "3D Viewer Server" /min python -u server.py --no-browser
    timeout /t 2 /nobreak >nul
    start "" "http://127.0.0.1:8000/"
    exit /b 0
)

echo.
echo Python을 찾지 못했습니다.
echo Python 3을 설치한 뒤 다시 실행해 주세요.
echo https://www.python.org/downloads/
echo.
pause
