
@echo off
title Starting AI Applications

REM Automatically detect project folder from this BAT file location
set "PROJECT_DIR=%~dp0"
set "PYTHON=%PROJECT_DIR%venv\Scripts\python.exe"

REM Check virtual environment
if not exist "%PYTHON%" (
    echo ERROR: Virtual environment not found!
    echo Expected: "%PYTHON%"
    pause
    exit /b 1
)

echo Starting Hirrx Match...

start "Hirrx Match" /min cmd /c "cd /d "%PROJECT_DIR%" && "%PYTHON%" -m streamlit run hirrx_match\app.py --server.port 8502 --server.headless true"

echo Starting NEET College...

start "NEET College" /min cmd /c "cd /d "%PROJECT_DIR%" && "%PYTHON%" -m streamlit run app.py --server.port 8501 --server.headless true"

REM Wait for applications to initialize
timeout /t 10 /nobreak >nul

REM Open exactly two browser tabs
start "" http://localhost:8502
start "" http://localhost:8501

exit
