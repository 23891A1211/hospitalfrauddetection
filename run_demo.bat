@echo off
REM Ayushman Bharat Fraud Detection - Quick Start Script (Windows)

echo ========================================
echo Ayushman Bharat Fraud Detection System
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python 3.9 or higher.
    pause
    exit /b 1
)

echo [OK] Python found
python --version

REM Check Node
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed. Please install Node.js 16 or higher.
    pause
    exit /b 1
)

echo [OK] Node.js found
node --version
echo.

REM Install Python dependencies
echo Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install Python dependencies
    pause
    exit /b 1
)
echo [OK] Python dependencies installed
echo.

REM Generate demo data
echo Generating demo data...
python scripts\generate_demo_data.py
if errorlevel 1 (
    echo [ERROR] Failed to generate demo data
    pause
    exit /b 1
)
echo [OK] Demo data generated
echo.

REM Install Node dependencies
echo Installing Node.js dependencies...
cd frontend
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install Node.js dependencies
    pause
    exit /b 1
)
cd ..
echo [OK] Node.js dependencies installed
echo.

REM Start backend
echo Starting backend server...
start "Backend Server" cmd /k "cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000"
echo [OK] Backend started
echo     API: http://localhost:8000
echo     Docs: http://localhost:8000/docs
echo.

REM Wait for backend
echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

REM Start frontend
echo Starting frontend...
start "Frontend Dashboard" cmd /k "cd frontend && npm start"
echo [OK] Frontend started
echo     Dashboard: http://localhost:3000
echo.

echo ========================================
echo System is running!
echo.
echo Next steps:
echo 1. Open http://localhost:3000 in your browser
echo 2. Go to 'Reports' tab and upload data\mock_claims.csv
echo 3. Click 'Run Fraud Analysis' on Dashboard
echo 4. Explore the results!
echo.
echo Close the terminal windows to stop the services
echo ========================================
echo.
pause
