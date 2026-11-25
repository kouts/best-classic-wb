@echo off
setlocal
set "python=%~dp0tmp\package-venv\Scripts\python.exe"
if not exist "%python%" (
  echo Set up the package virtual environment in tmp\package-venv. See packages\README.md. 1>&2
  exit /b 1
)
"%python%" "%~dp0tools\bcwb.py" %*
exit /b %errorlevel%
