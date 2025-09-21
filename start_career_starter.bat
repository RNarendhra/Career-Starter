@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo ========================================
echo    Career Starter - One-Click Run
echo ========================================
echo.

echo Starting Career Starter Application...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call "%SCRIPT_DIR%venv\Scripts\activate.bat"
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo Error: Failed to upgrade pip
    pause
    exit /b 1
)
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

REM Start the backend server
echo.
echo ========================================
echo    Starting Career Starter Backend
echo ========================================
echo.
echo Backend will start on: http://localhost:8000
echo Frontend: Open index.html in your browser
echo.
echo Press Ctrl+C to stop the application
echo.

start "Career Starter Backend" cmd /k "cd /d ""%SCRIPT_DIR%"" && call ""%SCRIPT_DIR%venv\Scripts\activate.bat"" && python main.py"

REM Wait a moment for server to start
timeout /t 3 /nobreak > nul

REM Open the frontend
echo Opening frontend...
start "" "%SCRIPT_DIR%index.html"

echo.
echo ========================================
echo    Application Started Successfully!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend: index.html (should open automatically)
echo.
echo To stop: Close the backend terminal window
echo.
pause

endlocal
