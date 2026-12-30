@echo off
setlocal
cd /d "%~dp0"
title Group 3 - Learning Garden
if not exist "scripts\run_classroom.py" goto extract
if not exist "frontend\dist\index.html" goto build
echo Learning Garden - Group 3 local classroom
set "PYTHON_LAUNCH="
for %%V in ("py -3.12" "python" "py -3") do (
  if not defined PYTHON_LAUNCH (
    %%~V -c "import sys; sys.exit(sys.version_info[:2] < (3,12))" >nul 2>&1 && set "PYTHON_LAUNCH=%%~V"
  )
)
if not defined PYTHON_LAUNCH goto missing
%PYTHON_LAUNCH% scripts\run_classroom.py --bootstrap %*
if errorlevel 1 goto fail
exit /b 0
:extract
echo Extract all files from Group-3-source.zip into a writable folder before starting.
goto fail
:build
echo This checkout needs a frontend build. Follow the steps in README.md or use the supplied source ZIP.
goto fail
:missing
echo Python 3.12 or later could not be found. Install Python 3.12 from python.org and enable Add to PATH.
:fail
echo See README.md for setup steps.
if not defined PPDK_NONINTERACTIVE pause
exit /b 1
