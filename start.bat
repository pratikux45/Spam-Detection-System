@echo off
cd /d "%~dp0backend"

set "PY_CMD=python"
where python >nul 2>&1 || set "PY_CMD=py"
%PY_CMD% --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Install Python 3.8+ and ensure it is available as python or py.
    pause
    exit /b 1
)

REM Create or reuse a per-project virtual environment for reliability
if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment in backend\venv ...
    "%PY_CMD%" -m venv venv
    if errorlevel 1 (
        echo Failed to create virtual environment. Ensure Python can create venvs.
        pause
        exit /b 1
    )
)

call venv\Scripts\activate.bat

echo Upgrading pip and installing required Python packages inside venv...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install requirements inside virtualenv. Inspect the output above.
    pause
    exit /b 1
)

echo Ensuring NLTK corpora and other one-time setup...
python setup.py
if errorlevel 1 (
    echo setup.py reported an error. You can re-run: python setup.py
)

if not exist "model.pkl" (
    echo Model not found — training first ^(one-time, ~1 min^)...
    python train_model.py
    if errorlevel 1 (
        echo Training failed. Check the logs and re-run: python train_model.py
        pause
        exit /b 1
    )
    echo.
)

echo Starting Spam Detection at http://127.0.0.1:5000
echo Open that URL in your browser — works from any code editor.
echo Keep this window open while using the app.
echo.
python app.py
pause
