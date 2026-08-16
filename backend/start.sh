#!/bin/bash

# Backend startup script

echo "Starting NeedX Backend..."

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -d "venv" ]; then
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
