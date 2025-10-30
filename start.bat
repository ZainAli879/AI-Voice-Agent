@echo off
echo ========================================
echo   Voice Assistant Startup Script
echo ========================================
echo.

REM Start the API server in a new window
echo Starting API Server...
start "Voice Assistant API" cmd /k "cd /d "%~dp0" && call venv\Scripts\activate && python api.py"

REM Wait a moment for the API to start
timeout /t 3 /nobreak >nul

REM Start the agent in a new window
echo Starting Voice Agent...
start "Voice Assistant Agent" cmd /k "cd /d "%~dp0" && call venv\Scripts\activate && python agent.py dev"

REM Wait a moment for services to start
timeout /t 3 /nobreak >nul

REM Open the client in the default browser
echo Opening Web Client...
start "" "client.html"

echo.
echo ========================================
echo   All services started!
echo ========================================
echo.
echo API Server: http://localhost:5000
echo Web Client: Opened in your browser
echo.
echo Press any key to exit this window...
pause >nul
