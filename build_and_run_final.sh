#!/bin/bash

# Final build and run script for Stock Tracker application
# This version uses optimized Docker setup with pre-built ML images

echo "🔧 Preparing final build of Stock Tracker application..."

# Create backup directory if not exists
mkdir -p backups

# Backup original requirements.txt
echo "📦 Backing up requirements.txt..."
cp requirements.txt backups/requirements.txt.original

# Create optimized requirements files
echo "✂️ Creating optimized requirement groups..."

# Core Django requirements (minimal)
cat > requirements-core.txt << 'EOF'
Django>=4.2.0,<5.0
djangorestframework>=3.14.0
psycopg2-binary>=2.9.0
requests>=2.28.0
python-decouple>=3.6
django-cors-headers>=4.0.0
yfinance>=0.2.0
pandas>=1.5.0
numpy>=1.24.0
scikit-learn>=1.2.0
beautifulsoup4>=4.6.3
matplotlib>=3.7.0
seaborn>=0.9.0
plotly>=5.0.0
pytest>=7.0.0
pytest-django>=4.5.0
EOF

# Separate ML requirements for pre-built images
cat > requirements-ml.txt << 'EOF'
tensorflow>=2.15.0  # Will use official tensorflow image instead
torch>=1.8.0        # Will use official pytorch image instead  
transformers>=4.35.0
huggingface-hub>=0.20.0
scipy>=1.7.0
EOF

# Update Dockerfile.backend to use multi-stage build with pre-built images
echo "🐳 Optimizing backend Dockerfile..."

cat > Dockerfile.backend.optimized << 'EOF'
# Use official TensorFlow image as base for ML components
FROM tensorflow/tensorflow:2.8.4-py3-jupyter AS ml-base

# Install PyTorch on top of TensorFlow (both need same CUDA version)
RUN pip install torch==1.7.0 torchvision==0.9.5 torchaudio==0.9.1 -f https://download.pytorch.org/whl/torch_stable.html

# Create final stage with lighter base
FROM python:3.8-slim AS production

# Copy ML components from ml-base stage  
COPY --from=ml-base /usr/local/lib/python3.8/site-packages /usr/local/lib/python3.8/site-packages 

# Install system dependencies for Python packages compilation 
RUN apt-get update && \
    apt-get install -y gcc postgresql-client git curl && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy core requirements first (for better caching)
COPY requirements-core.txt .
RUN pip install --no-cache-dir -r requirements-core.txt

# Install ML-specific packages from separate file  
COPY requirements-ml.txt . 
RUN pip install --no-cache-dir -r requirements-ml.txt  

# Copy project files
COPY backend/ .

# Expose port 8000 for Django development server
EXPOSE 8000

# Run the application with gunicorn (production ready)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "backend.wsgi:application"]
EOF

# Update docker-compose.yml to use optimized Dockerfile and services
echo "🔄 Updating docker-compose.yml for better performance..."

cat > docker-compose.optimized.yml << 'EOF'
version: '3.9'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: stocktracker_db
      POSTGRES_USER: django_user  
      POSTGRES_PASSWORD: django_password
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    ports:
      - "5432:5432"

  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend.optimized 
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - ./backend:/app/backend
    ports:
      - "8000:8000"
    environment:
      - DEBUG=1
      - DATABASE_URL=postgresql://django_user:django_password@db:5432/stocktracker_db 
    depends_on:
      - db

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend  
    volumes:
      - ./frontend:/app/src
      - /app/node_modules # Anonymous volume to cache node modules between builds
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000 
      - CHOKIDAR_USEPOLLING=true

volumes:
  postgres_data:
EOF

# Backup original docker-compose.yml and Dockerfile.backend  
cp docker-compose.yml backups/docker-compose.original.yml
cp Dockerfile.backend backups/Dockerfile.backend.original  

# Replace with optimized versions  
mv docker-compose.optimized.yml docker-compose.yml 
mv Dockerfile.backend.optimized Dockerfile.backend 

echo "🚀 Starting final build process..." 

# Build using multiple stages for better performance and caching layers
docker-compose up --build

# Restore original files after successful completion (optional)
if [ $? -eq 0 ]; then  
    echo "✅ Final build completed successfully!"
    
    # Optional: Uncomment below lines to restore originals automatically 
    # mv backups/requirements.txt.original requirements.txt  
    # mv backups/docker-compose.original.yml docker-compose.yml
    # mv backups/Dockerfile.backend.original Dockerfile.backend
    
else   
    echo "❌ Build failed! Restoring original configuration..."
    
    # Restore original files if build fails  
    cp backups/requirements.txt.original requirements.txt || true 
    cp backups/docker-compose.original.yml docker-compose.yml || true  
    cp backups/Dockerfile.backend.original Dockerfile.backend || true 
    
fi  

echo ""
echo "📊 To monitor services:"
echo "- Backend: http://localhost:8000"  
echo "- Frontend React app: http://localhost:3000"
echo "" 
echo "🔧 Useful commands:"  
echo "- docker-compose logs -f (view all container logs)"   
echo "- docker-compose down (stop and remove containers)"
echo "- docker-compose up -d (run in background)"