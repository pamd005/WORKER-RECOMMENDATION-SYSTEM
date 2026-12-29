@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

title Worker Recommendation System - Launcher

echo ==================================================
echo    Worker Recommendation System - Project Runner
echo ==================================================
echo.

if /i "%~1"=="python" goto run_python
if /i "%~1"=="docker" goto run_docker
if /i "%~1"=="pull" goto git_pull

echo Choose how to run the project:
echo   [1] Run with Python + SQLite (Instant - no Docker/XAMPP needed)
echo   [2] Run with Docker (PHP 8.2 + MySQL 8.0)
echo   [3] Pull latest changes from Git, then run with Python
echo   [4] Exit
echo.
choice /c 1234 /n /m "Enter your choice (1-4): "

if errorlevel 4 exit /b 0
if errorlevel 3 goto git_pull
if errorlevel 2 goto run_docker
if errorlevel 1 goto run_python

:git_pull
where git >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git is not installed or not in PATH.
    pause
    exit /b 1
)
echo Pulling latest changes...
git pull
if errorlevel 1 (
    echo [WARN] git pull failed or no remote configured. Continuing anyway...
)
echo.
goto run_python

:run_python
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    pause
    exit /b 1
)
echo Starting Worker Recommendation System on http://127.0.0.1:8000/ ...
echo Press Ctrl+C in this window to stop the server.
echo.
start "" "http://127.0.0.1:8000/"
python app.py
if errorlevel 1 (
    echo [ERROR] Server exited with an error.
    pause
)
exit /b 0

:run_docker
where docker >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed or not in PATH.
    pause
    exit /b 1
)
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Desktop is not running. Please start Docker Desktop and try again.
    pause
    exit /b 1
)
echo Starting PHP + MySQL containers on http://localhost:8080/ ...
echo Press Ctrl+C to stop the containers.
echo.
start "" "http://localhost:8080/"
docker compose up --build
if errorlevel 1 (
    echo [ERROR] Docker Compose exited with an error.
    pause
)
exit /b 0
