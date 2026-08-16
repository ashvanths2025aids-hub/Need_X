# Backend startup script for Windows

Write-Host "Starting NeedX Backend..." -ForegroundColor Green

# Activate virtual environment
if (-not (Test-Path "venv")) {
    python -m venv venv
}
.\venv\Scripts\Activate.ps1

# Install dependencies if needed
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
