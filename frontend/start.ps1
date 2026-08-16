# Frontend startup script for Windows

Write-Host "Starting NeedX Frontend..." -ForegroundColor Green

# Install dependencies if needed
if (-not (Test-Path "node_modules")) {
    npm install
}

# Start development server
npm run dev
