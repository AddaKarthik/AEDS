@echo off
setlocal
cd /d "%~dp0"
title BazaarFlow - Streamlit Launcher

echo ==========================================
echo       BazaarFlow - AEDS Milestone 1
echo ==========================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set PY=py -3
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python was not found.
        echo Install Python 3.10 or newer from https://www.python.org/downloads/
        echo During installation, enable "Add Python to PATH".
        pause
        exit /b 1
    )
    set PY=python
)

echo Checking Python...
%PY% --version
if errorlevel 1 goto failed

echo.
echo Installing required packages (first run only)...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto failed

echo.
echo Launching BazaarFlow in your browser...
%PY% -m streamlit run app.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo Launcher stopped because an error occurred.
echo Copy the error message above and share it for troubleshooting.
pause
exit /b 1
