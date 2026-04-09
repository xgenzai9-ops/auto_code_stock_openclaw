#!/bin/bash

# Script to build and run the Stock Tracker application with Docker
# This script automatically fixes requirements.txt issues before building

echo "🔧 Preparing to build and run Stock Tracker application..."

# Backup original requirements.txt
echo "📦 Backing up requirements.txt..."
cp requirements.txt requirements.txt.backup

# Remove JavaScript packages from requirements.txt (they don't belong in backend)
echo "✂️ Removing frontend JS packages from backend requirements..."
sed -i '' '/chart.js>=4.3.0/d' requirements.txt
sed -i '' '/react-chartjs-2>=5.2.0/d' requirements.txt

# Build and run with Docker Compose
echo "🐳 Building and starting containers with docker-compose..."
docker-compose up --build

# Restore original requirements.txt after build
echo "🔄 Restoring original requirements.txt..."
mv requirements.txt.backup requirements.txt

echo "✅ Build process completed! Frontend available at http://localhost:3000, Backend at http://localhost:8000"