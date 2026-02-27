@echo off
REM MemoDesk Startup Script for Windows
echo.
echo ====================================
echo   MemoDesk - Starting Application
echo ====================================
echo.

REM Change to the directory where this batch file is located
cd /d "%~dp0"

echo Current directory: %CD%
echo.

REM Check if templates folder exists
if not exist "templates\" (
    echo ERROR: templates folder not found!
    echo Make sure you're running this from the project root
    pause
    exit /b 1
)

REM Check if static folder exists
if not exist "static\" (
    echo ERROR: static folder not found!
    pause
    exit /b 1
)

echo Folders verified successfully
echo.
echo Starting Flask server...
echo.

python run.py

pause
