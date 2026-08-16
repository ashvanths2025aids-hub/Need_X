# NeedX Deployment Script for Windows

Write-Host "Starting NeedX deployment..." -ForegroundColor Green

# Build and start services
docker-compose -f docker/docker-compose.yml up -d --build

Write-Host "Deployment complete!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
