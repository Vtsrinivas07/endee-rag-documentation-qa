@echo off
REM Quick Start Script for Endee RAG System (Windows)
REM This script sets up and runs the system automatically

echo ================================================
echo   Endee RAG System - Quick Start
echo ================================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

REM Step 1: Start Endee
echo Step 1: Starting Endee vector database...
docker-compose up -d

REM Wait for Endee to be ready
echo Waiting for Endee to be ready...
timeout /t 5 /nobreak >nul

REM Check if Endee is responding
curl -s http://localhost:8080/api/v1/index/list >nul 2>&1
if errorlevel 1 (
    echo Error: Endee failed to start. Check logs with: docker-compose logs
    exit /b 1
)

echo Endee is running!

REM Step 2: Install Python dependencies
echo.
echo Step 2: Installing Python dependencies...
pip install -r requirements.txt

REM Step 3: Run the system
echo.
echo Step 3: Running the RAG system...
echo.
python main.py --mode both --docs-dir ./sample_docs

echo.
echo ================================================
echo   Setup Complete!
echo ================================================
echo.
echo To stop Endee: docker-compose down
echo To restart: docker-compose up -d
echo.
