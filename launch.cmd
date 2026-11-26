@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -c "import exchange_calendars" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
if not exist "desktop\bin\TradeTerminal.exe" goto failed
start "" "%~dp0desktop\bin\TradeTerminal.exe"
if errorlevel 1 goto failed
exit /b 0

:failed
echo Startup failed. Read the message above for details.
pause
exit /b 1
