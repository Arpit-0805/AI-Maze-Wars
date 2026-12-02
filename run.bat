@echo off
setlocal
title AI Maze Wars - The Intelligent Arena

echo ========================================================
echo      AI MAZE WARS - THE INTELLIGENT ARENA (Launcher)
echo ========================================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    where py >nul 2>nul
    if %errorlevel% neq 0 (
        echo [ERROR] Python is not installed or not found in PATH.
        echo Please install Python 3.10+ from https://www.python.org/downloads/
        echo Make sure to check "Add Python to PATH" during installation.
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
    )
) else (
    set PYTHON_CMD=python
)

echo [INFO] Found Python:
%PYTHON_CMD% --version
echo.

if not exist "venv" (
    echo [INFO] Creating local virtual environment...
    %PYTHON_CMD% -m venv venv
    if %errorlevel% neq 0 (
        echo [WARNING] Could not create virtual environment. Using global Python.
        goto :INSTALL_DEPS
    )
)

if exist "venv\Scripts\activate.bat" (
    echo [INFO] Activating virtual environment...
    call venv\Scripts\activate.bat
    set PYTHON_CMD=python
)

:INSTALL_DEPS
echo [INFO] Checking and installing dependencies from requirements.txt...
%PYTHON_CMD% -m pip install --upgrade pip >nul 2>nul
%PYTHON_CMD% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install required libraries.
    echo Try running manually: %PYTHON_CMD% -m pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo [INFO] Launching AI Maze Wars...
echo.
%PYTHON_CMD% main.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] The game exited unexpectedly with an error.
    pause
    exit /b 1
)

endlocal
