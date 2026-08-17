@echo off
echo ============================================
echo   AgriVision - Starting Servers
echo ============================================
echo.

REM Fix Windows OpenMP/PyTorch DLL conflict
set KMP_DUPLICATE_LIB_OK=TRUE

echo [1/2] Starting Backend on http://localhost:8000 ...
start "AgriVision Backend" cmd /k "set KMP_DUPLICATE_LIB_OK=TRUE && cd /d %~dp0backend && python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000"

timeout /t 4 /nobreak >nul

echo [2/2] Starting Frontend on http://localhost:3002 ...
start "AgriVision Frontend" cmd /k "cd /d %~dp0frontend && npm start"

echo.
echo ============================================
echo   Backend  : http://localhost:8000
echo   Frontend : http://localhost:3002
echo   API Docs : http://localhost:8000/docs
echo ============================================
echo.
pause
