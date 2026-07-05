@echo off
echo ================================================
echo  PulseAI - Real-Time Market Intelligence Agent
echo  100%% Free Stack: Groq + yfinance + ChromaDB
echo ================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (echo [ERROR] Python not found. Install Python 3.11+ & exit /b 1)

:: Check if .env has GROQ_API_KEY set
findstr /C:"your-groq-api-key-here" backend\.env >nul 2>&1
if %errorlevel% == 0 (
    echo [WARNING] Add your free Groq API key to backend\.env
    echo Get it free at: https://console.groq.com
    echo.
)

:: Backend setup
echo [1/3] Setting up backend virtual environment...
if not exist backend\venv (
    python -m venv backend\venv
)
call backend\venv\Scripts\activate.bat
pip install -r backend\requirements.txt -q

:: Create data dirs
mkdir backend\data\chroma 2>nul
mkdir backend\data\audio 2>nul
mkdir backend\data\charts 2>nul

:: Frontend setup
echo [2/3] Installing frontend dependencies...
cd frontend
call npm install --silent
cd ..

:: Start backend
echo [3/3] Starting backend on http://localhost:8000
echo       API docs: http://localhost:8000/docs
start "PulseAI Backend" cmd /k "cd backend && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --port 8000"

:: Wait and start frontend
timeout /t 3 /nobreak >nul
echo       Starting frontend on http://localhost:3000
start "PulseAI Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ================================================
echo  PulseAI is starting up!
echo  Backend:  http://localhost:8000/docs
echo  Frontend: http://localhost:3000
echo ================================================
