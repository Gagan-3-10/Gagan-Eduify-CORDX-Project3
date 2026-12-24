@echo off
rem Double-click this file to install (first time only) and start CORDX.
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% -m pip install -q -r requirements.txt
if errorlevel 1 (
  echo.
  echo Could not install. Is Python installed? Get it from python.org and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
%PY% app.py
pause
