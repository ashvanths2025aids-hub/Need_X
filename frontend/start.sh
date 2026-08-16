#!/bin/bash

# Frontend startup script

echo "Starting NeedX Frontend..."

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    npm install
fi

# Start development server
npm run dev
