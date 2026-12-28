@echo off
rem Double-click this file to open the demo page. Keep this window open while presenting.
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (set "PY=.venv\Scripts\python.exe") else (set "PY=python")
"%PY%" -m streamlit run app.py
echo.
echo The demo has stopped. If you see an error above, copy it.
pause
