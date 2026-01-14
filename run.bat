@echo off
REM ============================================
REM Gmail to Sheets - Quick Run Script
REM ============================================

echo.
echo ========================================
echo Gmail to Sheets Automation
echo ========================================
echo.

cd backend

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate
echo.

REM Check if dependencies are installed
echo Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
)

REM Check if .env exists
if not exist ".env" (
    echo.
    echo ========================================
    echo WARNING: .env file not found!
    echo ========================================
    echo.
    echo Please create a .env file with:
    echo   SPREADSHEET_ID=your_sheet_id_here
    echo.
    echo Copy from .env.example:
    echo   copy .env.example .env
    echo.
    pause
    exit /b 1
)

REM Check if credentials exist
if not exist "credentials\credentials.json" (
    echo.
    echo ========================================
    echo WARNING: credentials.json not found!
    echo ========================================
    echo.
    echo Please download OAuth credentials from:
    echo   https://console.cloud.google.com/
    echo.
    echo Save as: backend\credentials\credentials.json
    echo.
    pause
    exit /b 1
)

REM Check if token exists
if not exist "credentials\token.json" (
    echo.
    echo ========================================
    echo OAuth token not found
    echo ========================================
    echo.
    echo Running authentication setup...
    echo.
    python auth_setup.py
    echo.
    if errorlevel 1 (
        echo Authentication failed!
        pause
        exit /b 1
    )
)

REM Start the application
echo.
echo ========================================
echo Starting Gmail to Sheets API...
echo ========================================
echo.
echo API will be available at:
echo   http://localhost:8000
echo.
echo API Documentation:
echo   http://localhost:8000/docs
echo.
echo To sync emails, open another terminal and run:
echo   curl -X POST http://localhost:8000/sync
echo.
echo Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

python main.py

REM Deactivate on exit
deactivate
