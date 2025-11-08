@echo off
REM NOVA GeoGuesser - Quick Start Script for Windows

echo.
echo ========================================
echo   NOVA GeoGuesser - Starting...
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found
    echo Copying .env.example to .env...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env and add your OpenRouter API key!
    echo Press any key to open .env in notepad...
    pause > nul
    notepad .env
)

REM Check if database exists, if not run setup
if not exist nova_geoguesser.db (
    echo First-time setup detected...
    echo Running setup script...
    python setup.py
    echo.
)

echo Starting Streamlit app...
echo.
echo The app will open in your browser automatically.
echo Press Ctrl+C to stop the server.
echo.

streamlit run nova_enhanced_app.py

pause
