@echo off
setlocal EnableExtensions EnableDelayedExpansion
title AI Developer Case - Setup and Launcher

REM ============================================================
REM NEET Assist + Hirrx Match
REM Run this file from the project root (the folder containing
REM neet_assist and hirrx_match).
REM ============================================================

cd /d "%~dp0"
set "PROJECT_ROOT=%CD%"
set "VENV=%PROJECT_ROOT%\.venv"
set "PYTHON_CMD="

echo.
echo ============================================================
echo   NEET Assist + Hirrx Match - Windows Setup
echo ============================================================
echo Project folder: %PROJECT_ROOT%
echo.

REM ---- 1. Check / install Python 3.11 -------------------------
where py >nul 2>&1
if not errorlevel 1 (
    py -3.11 --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=py -3.11"
)

if not defined PYTHON_CMD (
    echo Python 3.11 was not found.
    where winget >nul 2>&1
    if errorlevel 1 (
        echo ERROR: winget is unavailable. Install Python 3.11 manually:
        echo https://www.python.org/downloads/
        echo During installation, enable "Add Python to PATH".
        pause
        exit /b 1
    )
    echo Installing Python 3.11 with Windows Package Manager...
    winget install --id Python.Python.3.11 -e --scope user --silent --accept-package-agreements --accept-source-agreements
    echo.
    echo Python installation was requested. Close this window, open a NEW
    echo Command Prompt, and run this BAT file again.
    pause
    exit /b 1
)

%PYTHON_CMD% --version
if errorlevel 1 (
    echo ERROR: Python 3.11 could not be started.
    pause
    exit /b 1
)

REM ---- 2. Create isolated virtual environment ----------------
if not exist "%VENV%\Scripts\python.exe" (
    echo.
    echo Creating project virtual environment...
    %PYTHON_CMD% -m venv "%VENV%"
    if errorlevel 1 (
        echo ERROR: Could not create virtual environment.
        pause
        exit /b 1
    )
)

set "VPY=%VENV%\Scripts\python.exe"
set "PIP=%VENV%\Scripts\python.exe -m pip"

echo.
echo Updating pip, setuptools and wheel...
"%VPY%" -m pip install --upgrade pip setuptools wheel
if errorlevel 1 goto :pip_error

REM ---- 3. Install application dependencies -------------------
REM If the project supplies requirements.txt, install it.
REM Also install the documented core stack to ensure both apps
REM have the shared runtime packages available.
echo.
echo Installing shared AI application dependencies...
"%VPY%" -m pip install streamlit pymupdf python-docx sentence-transformers faiss-cpu rank-bm25 pandas openpyxl
if errorlevel 1 goto :pip_error

if exist "%PROJECT_ROOT%\requirements.txt" (
    echo.
    echo Installing project-specific requirements.txt...
    "%VPY%" -m pip install -r "%PROJECT_ROOT%\requirements.txt"
    if errorlevel 1 goto :pip_error
) else (
    echo.
    echo NOTE: requirements.txt was not found in the project root.
    echo Installed the core packages identified from the design note.
)

REM ---- 4. Install Ollama -------------------------------------
echo.
echo Checking Ollama...
where ollama >nul 2>&1
if not errorlevel 1 goto :ollama_found

where winget >nul 2>&1
if errorlevel 1 (
    echo Ollama is not installed and winget is unavailable.
    echo Install Ollama manually from https://ollama.com/download/windows
    goto :ollama_skip
)

echo Installing Ollama...
winget install --id Ollama.Ollama -e --silent --accept-package-agreements --accept-source-agreements
if errorlevel 1 (
    echo WARNING: Ollama installation could not be completed automatically.
    echo Install it manually from https://ollama.com/download/windows
    goto :ollama_skip
)

REM Refresh PATH for this process and check common install locations.
set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama;C:\Program Files\Ollama"
where ollama >nul 2>&1
if errorlevel 1 (
    echo Ollama was installed, but this window cannot find its command yet.
    echo Restart Windows or open a new Command Prompt, then run this BAT again.
    goto :ollama_skip
)

:ollama_found
echo Ollama command found.
echo.
echo Downloading the Qwen2.5 3B model (approximately 1.9 GB)...
ollama pull qwen2.5:3b
if errorlevel 1 (
    echo WARNING: Model download failed. Check internet connectivity,
    echo start Ollama, and run: ollama pull qwen2.5:3b
) else (
    echo Qwen2.5 3B model is available locally.
)

:ollama_skip

REM ---- 5. Run unit tests -------------------------------------
echo.
echo ============================================================
echo   Running available Python unit tests
echo ============================================================

set "TESTS_FOUND=0"

if exist "%PROJECT_ROOT%\neet_assist\tests" (
    set "TESTS_FOUND=1"
    echo.
    echo [NEET Assist tests]
    "%VPY%" -m unittest discover -s "%PROJECT_ROOT%\neet_assist\tests" -v
    if errorlevel 1 echo WARNING: NEET Assist tests reported failures.
)

if exist "%PROJECT_ROOT%\hirrx_match\tests" (
    set "TESTS_FOUND=1"
    echo.
    echo [Hirrx Match tests]
    "%VPY%" -m unittest discover -s "%PROJECT_ROOT%\hirrx_match\tests" -v
    if errorlevel 1 echo WARNING: Hirrx Match tests reported failures.
)

if exist "%PROJECT_ROOT%\tests" (
    set "TESTS_FOUND=1"
    echo.
    echo [Project root tests]
    "%VPY%" -m unittest discover -s "%PROJECT_ROOT%\tests" -v
    if errorlevel 1 echo WARNING: Root tests reported failures.
)

if "%TESTS_FOUND%"=="0" (
    echo No tests folder was found in the expected locations.
    echo Expected: neet_assist\tests, hirrx_match\tests, or tests
)

REM ---- 6. Offer application launch ---------------------------
echo.
echo ============================================================
echo   Setup completed - Application launcher
echo ============================================================
echo 1. Launch NEET Assist
echo 2. Launch Hirrx Match
echo 3. Exit
echo.
choice /c 123 /n /m "Select an option [1-3]: "

if errorlevel 3 goto :finish
if errorlevel 2 goto :launch_hirrx
if errorlevel 1 goto :launch_neet

:launch_neet
set "APP_DIR=%PROJECT_ROOT%\neet_assist"
if not exist "%APP_DIR%" (
    echo ERROR: neet_assist folder was not found.
    goto :finish
)
set "APP_FILE="
for %%F in (app.py streamlit_app.py main.py) do (
    if exist "%APP_DIR%\%%F" if not defined APP_FILE set "APP_FILE=%%F"
)
if not defined APP_FILE (
    echo Could not auto-detect NEET Assist entry point.
    echo Expected one of: app.py, streamlit_app.py, main.py
    goto :finish
)
echo Launching NEET Assist: %APP_DIR%\%APP_FILE%
cd /d "%APP_DIR%"
"%VENV%\Scripts\python.exe" -m streamlit run "%APP_FILE%"
goto :finish

:launch_hirrx
set "APP_DIR=%PROJECT_ROOT%\hirrx_match"
if not exist "%APP_DIR%" (
    echo ERROR: hirrx_match folder was not found.
    goto :finish
)
set "APP_FILE="
for %%F in (app.py streamlit_app.py main.py) do (
    if exist "%APP_DIR%\%%F" if not defined APP_FILE set "APP_FILE=%%F"
)
if not defined APP_FILE (
    echo Could not auto-detect Hirrx Match entry point.
    echo Expected one of: app.py, streamlit_app.py, main.py
    goto :finish
)
echo Launching Hirrx Match: %APP_DIR%\%APP_FILE%
cd /d "%APP_DIR%"
"%VENV%\Scripts\python.exe" -m streamlit run "%APP_FILE%"
goto :finish

:pip_error
echo.
echo ERROR: A Python package installation failed.
echo Check the error above, internet connection, and Python compatibility.
echo If FAISS fails to install, confirm you are using 64-bit Python 3.11.
pause
exit /b 1

:finish
echo.
echo Finished. Your Python environment is stored in:
echo %VENV%
echo.
pause
endlocal
