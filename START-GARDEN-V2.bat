@echo off
setlocal
title PPDK - Learning Garden V2 - Port 8042
echo PPDK Learning Garden V2 - Windows
cd /d "%~dp0"
if not exist "frontend\dist\index.html" goto extract
if not exist "backend\manage.py" goto extract
echo [1/4] Checking Python 3.12 or newer...
set "PY="
for %%P in ("py -3.13" "py -3.12" "py -3" "python") do (
  if not defined PY (
    %%~P -c "import sys;sys.exit(sys.version_info[:2] < (3,12))" >nul 2>&1 && set "PY=%%~P"
  )
)
if not defined PY goto missing
echo Using %PY%
if not exist .demo-env\Scripts\python.exe (
  %PY% -m venv .demo-env || goto fail
)
set "RUN=.demo-env\Scripts\python.exe"
echo [2/4] Installing Django dependencies...
"%RUN%" -m pip install -r requirements.txt || goto fail
echo [3/4] Preparing local demo database...
set "DJANGO_DB_PATH=%CD%\member1-demo.sqlite3"
"%RUN%" backend\manage.py migrate --noinput || goto fail
if not exist ".demo-ready" (
  "%RUN%" backend\manage.py loaddata demo_data || goto fail
  echo seeded >.demo-ready
)
"%RUN%" backend\manage.py loaddata activities || goto fail
echo [4/4] Starting Learning Garden V2 on port 8042. Keep this window open.
"%RUN%" backend\garden_demo.py || goto fail
exit /b 0
:extract
echo Please extract ALL files from the ZIP first. Do not run from inside the ZIP.
goto fail
:missing
echo Python 3.12+ was not detected. Install Python 3.13 with Add Python to PATH, then retry.
echo https://www.python.org/downloads/windows/
:fail
echo Please send a screenshot of this window including the step above.
pause
exit /b 1
