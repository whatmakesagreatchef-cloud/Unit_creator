@echo off
echo ========================================
echo North Metro TAFE Unit Generator
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from nodejs.org
    pause
    exit /b 1
)

echo Checking dependencies...
echo.

REM Check Python dependencies
cd python_backend
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing Python dependencies...
    pip install -r ../requirements.txt
)

cd ..

REM Check Node dependencies
cd electron_app
if not exist "node_modules\" (
    echo Installing Node.js dependencies...
    call npm install
)

echo.
echo Starting application...
echo.

REM Start the app
call npm start

cd ..
