# start.ps1 - Start Bus Management System
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "BUS MANAGEMENT SYSTEM" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "Starting at: 2026-01-23 15:33:49" -ForegroundColor Gray

# Check virtual environment
if (-not (Test-Path "venv")) {
    Write-Host "Error: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Run: .\setup.ps1" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "
Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\activate.ps1

# Check and initialize database
if (-not (Test-Path "instance\attendance.db")) {
    Write-Host "Initializing database..." -ForegroundColor Yellow
    python -c "from database import Database; db = Database()"
}

Write-Host "
Starting Flask server..." -ForegroundColor Green
Write-Host "Application URL: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Admin Login: admin / admin123" -ForegroundColor Cyan
Write-Host "
Press Ctrl+C to stop the server" -ForegroundColor Yellow

# Set environment variables
\ = "app.py"
\ = "development"

# Run the application
flask run --host=0.0.0.0 --port=5000
