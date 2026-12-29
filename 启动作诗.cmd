@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "OMP_NUM_THREADS=2"
set "SJ_PY=python"
if not exist "%SJ_PY%" set "SJ_PY=python"
if exist "%~dp0.venv\Scripts\python.exe" set "SJ_PY=%~dp0.venv\Scripts\python.exe"
if defined SHIJING_PYTHON set "SJ_PY=%SHIJING_PYTHON%"
"%SJ_PY%" -X utf8 shijing.py --model both --interactive
if errorlevel 1 (
  echo Python, NumPy and PyTorch are required. See README.md.
  pause
)
endlocal
