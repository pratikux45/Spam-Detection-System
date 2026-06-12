@echo off
REM One-time setup (Windows)
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
python backend\setup.py

echo Setup finished. Run the server with:
echo    python backend\app.py
pause
