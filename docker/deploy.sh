#!/bin/bash

# NeedX Deployment Script

echo "Starting NeedX deployment..."

# Build and start services
docker-compose -f docker/docker-compose.yml up -d --build

echo "Deployment complete!"
echo "Frontend: http://localhost:5173"
echo "Backend API: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
