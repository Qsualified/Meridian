@echo off
setlocal
cd /d "%~dp0"
python render.py %*
if errorlevel 1 (
  echo Render interrupted. See log above.
  if "%~1"=="" pause
  exit /b 1
)
echo Done.
if "%~1"=="" pause
exit /b 0