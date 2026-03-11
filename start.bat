@echo off
echo ========================================
echo    PRAVESHA AI - Bus Management System
echo ========================================
echo.
echo Initializing system...

REM Activate virtual environment if exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Initialize database
echo Initializing database...
python -c "from database import init_db; init_db(); print('Database ready')"

REM Start the application
echo.
echo ========================================
echo Starting Pravesha AI Application...
echo ========================================
echo.
echo Access URLs:
echo 1. Application: http://localhost:5000
echo.
echo Login Credentials:
echo - Admin:    admin / admin123
echo - Driver:   driver / driver123
echo.
echo Press Ctrl+C to stop the application
echo ========================================
echo.

REM Start Flask application
python app.py

pause
