@echo off
echo.
echo  ============================================
echo   DSIE CODEX JUNGLE — Starting API Server
echo  ============================================
echo.

cd /d Z:\dsie_codex_jungle

if not exist ".env" (
    echo [ERROR] .env file not found. Copy .env.example to .env and fill in values.
    pause
    exit /b 1
)

if not exist "venv\Scripts\activate.bat" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    echo [INFO] Installing dependencies...
    venv\Scripts\pip install -r requirements.txt
)

echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

echo [INFO] Starting Jungle API on port 8000...
echo [INFO] Docs available at http://127.0.0.1:8000/docs
echo.
python main.py
