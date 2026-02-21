@echo off
REM Compliance QA Pipeline - Quick Start Script for Windows

echo.
echo ========================================
echo Compliance QA Pipeline - Quick Start
echo ========================================
echo.

REM Check if .env exists
if not exist ".env" (
    echo [!] .env file not found!
    echo Creating .env from template...
    copy .env.example .env
    echo [*] Please fill in the .env file with your Azure credentials
    echo [*] Then run this script again
    pause
    exit /b 1
)

REM Activate virtual environment
echo [*] Activating Python environment...
call .venv\Scripts\activate.bat

REM Install dependencies if needed
echo [*] Checking dependencies...
pip install -e . -q

REM Run tests
echo.
echo [*] Running tests...
pytest backend/tests/ -v --tb=short

if errorlevel 1 (
    echo [!] Tests failed! Fix issues before starting server.
    pause
    exit /b 1
)

REM Start the server
echo.
echo [*] Starting FastAPI server...
echo [*] Access Swagger UI at: http://localhost:8000/docs
echo [*] Press Ctrl+C to stop
echo.

uvicorn backend.src.api.server:app --reload --port 8000

pause
