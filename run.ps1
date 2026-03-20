# Terminal Ladder Bootstrap for Windows
$VENV_DIR = ".venv"

# Check for Python
if (!(Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Python not found! Please install Python 3.12 or newer from python.org" -ForegroundColor Red
    Pause
    exit
}

# Check if .venv exists
if (!(Test-Path $VENV_DIR)) {
    Write-Host "First time setup: Creating virtual environment and installing dependencies..." -ForegroundColor Cyan
    python -m venv $VENV_DIR
    & "$VENV_DIR\Scripts\python.exe" -m pip install --upgrade pip
    & "$VENV_DIR\Scripts\python.exe" -m pip install -e .
}

# Run the app
Write-Host "Launching Terminal Ladder..." -ForegroundColor Green
& "$VENV_DIR\Scripts\terminal-ladder.exe" $args
