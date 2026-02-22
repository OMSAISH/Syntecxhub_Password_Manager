# Setup script for PasswordManagerProject (PowerShell)
# Checks Python version, creates a venv, upgrades pip, and installs dependencies.

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python is not found on PATH. Please install Python 3.10+ and add it to PATH." -ForegroundColor Red
    exit 1
}

$versionOutput = & python --version 2>&1
if ($versionOutput -match 'Python (\d+)\.(\d+)\.(\d+)') {
    $major = [int]$matches[1]; $minor = [int]$matches[2];
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
        Write-Host "Python 3.10 or newer is required. Found: $versionOutput" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "Could not determine Python version. Found: $versionOutput" -ForegroundColor Yellow
}

# Create venv if missing
if (-not (Test-Path .venv)) {
    python -m venv .venv
    Write-Host "Virtual environment created at .venv" -ForegroundColor Green
} else {
    Write-Host ".venv already exists, skipping creation." -ForegroundColor Yellow
}

# Upgrade pip and install dependencies
Write-Host "Upgrading pip and installing dependencies..."
& .\.venv\Scripts\python -m pip install --upgrade pip
& .\.venv\Scripts\python -m pip install -r requirements.txt

Write-Host "\nSetup complete. To activate the venv in PowerShell run: .\\.venv\\Scripts\\Activate.ps1" -ForegroundColor Green
Write-Host "Then run the manager with: python manager.py"
