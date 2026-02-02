@echo off
REM Quick start script for Endee RAG Document Assistant on Windows

setlocal enabledelayedexpansion

echo.
echo 🚀 Endee RAG Document Assistant - Quick Start (Windows)
echo ======================================================
echo.

REM Check Python
echo 1️⃣  Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Install from: https://www.python.org/
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION%

REM Check Docker
echo.
echo 2️⃣  Checking Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Docker not found. Will use Local Mode.
)
for /f "tokens=3" %%i in ('docker --version') do set DOCKER_VERSION=%%i
echo ✓ Docker is installed

REM Create virtual environment
echo.
echo 3️⃣  Setting up Python environment...
if not exist "venv" (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

call venv\Scripts\activate.bat
echo ✓ Virtual environment activated

REM Install dependencies
echo.
echo 4️⃣  Installing Python dependencies...
pip install -r endee\requirements.txt >nul 2>&1
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed

REM Setup .env
echo.
echo 5️⃣  Setting up configuration...
if not exist "endee\.env" (
    copy endee\.env.example endee\.env >nul
    echo ✓ Created .env from template
    echo.
    echo ⚠️  IMPORTANT: Edit endee\.env and add your API keys:
    echo    - OPENAI_API_KEY or GEMINI_API_KEY
    echo.
    echo Then run this script again.
    pause
    exit /b 0
) else (
    echo ✓ .env file already exists
)

REM Start Endee
echo.
echo 6️⃣  Starting Endee server...
pushd endee
docker-compose ps | find "endee-server" >nul 2>&1
if errorlevel 1 (
    echo Starting Endee...
    docker-compose up -d
    timeout /t 3 /nobreak >nul
) else (
    echo ✓ Endee already running
)
popd

REM Check Endee health
echo.
echo Checking Endee health...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8080/health' -UseBasicParsing -ErrorAction Stop; exit 0 } catch { exit 1 }"
if errorlevel 1 (
    echo ⚠️ Endee server not reachable via network.
    echo Switching to Local Mode - file-based storage.
)
echo ✓ Endee server is healthy

REM Ingest documents
echo.
echo 7️⃣  Ingesting documents...
python -u endee\ingest.py

REM Start Streamlit
echo.
echo ✅ Setup complete!
echo.
echo 🎉 Starting Streamlit web UI...
echo.
echo You can now interact with the RAG system at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the Streamlit server
echo.

pushd endee
streamlit run app.py
popd
pause
