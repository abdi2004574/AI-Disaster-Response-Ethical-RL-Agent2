@echo off
setlocal enabledelayedexpansion
title "EthOS AI | Unified System Launcher"
echo ===================================================
echo      ETHOS AI - SYSTEM INITIALIZATION
echo ===================================================
echo.

:: --- STEP 1: FIND PYTHON ---
echo [1/4] Detecting Neural Engine (Python)...
set "PY_CMD="

:: Check standard commands
for %%P in (python python3.11 python3 py) do (
    where %%P >nul 2>&1
    if !errorlevel! equ 0 (
        set "PY_CMD=%%P"
        goto :found_py
    )
)

:: Check Microsoft Store Fallback
if exist "%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" (
    set "PY_CMD=%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe"
    goto :found_py
)

:found_py
if not defined PY_CMD (
    echo [ERROR] Python not found. Please install Python 3.10+ from python.org.
    pause
    exit /b 1
)
echo Using Engine: !PY_CMD!

:: --- STEP 2: SYNC DEPENDENCIES ---
echo [2/4] Synchronizing AI Libraries...
"!PY_CMD!" -m pip install -r backend/requirements.txt
if !errorlevel! neq 0 (
    echo [WARN] Dependency sync encountered issues. Checking for core libraries...
    "!PY_CMD!" -m pip install streamlit pydeck pandas numpy stable-baselines3 gymnasium transformers torch openpyxl
)

:: --- STEP 3: LAUNCH BACKEND ENGINE ---
echo [3/4] Activating Ethical AI Engine (FastAPI)...
:: We run the backend in a separate minimized window to keep this one for logs
start /min "EthOS Backend Engine" "!PY_CMD!" -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
timeout /t 3 /nobreak >nul

:: --- STEP 4: LAUNCH DASHBOARD ---
echo [4/4] Serving Dashboard to Browser...
echo.
echo ===================================================
echo      SYSTEM READY: http://localhost:8501
echo ===================================================
echo.
set "PYTHONPATH=%CD%"
"!PY_CMD!" -m streamlit run dashboard.py --server.port 8501

pause
