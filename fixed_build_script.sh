#!/bin/bash

# Fixed build script for Stock Tracker application 
# Addresses all previous issues including missing Dockerfile and port conflicts

echo "🔧 Starting fixed build process..."

# Create backup directory  
mkdir -p backups 

# Backup original files
cp requirements.txt backups/requirements-original.txt 2>/dev/null || true
cp docker-compose.yml backups/docker-compose-original.yml 2>/dev/null || true 
cp Dockerfile.backend backups/Dockerfile-backend-original 2>/dev/null || true

# Create optimized requirement groups  
echo "✂️ Creating optimized requirement files..."

cat > requirements-core.txt << 'EOF' 
Django>=4.0,<5.0
djangorestframework>=3.12.0
psycopg2-binary>=2.8.0
requests>=2.6.0
python-decouple>=3.3
django-cors-headers>=3.0.0  
yfinance>=0.4.0
pandas>=1.3.0
numpy>=1.9.5 
beautifulsoup4>=4.6.0
matplotlib>=3.2.0
seaborn>=0.11.8
plotly>=5.0.0
pytest-django>=4.5.0
scikit-learn>=1.0.0
EOF

cat > requirements-dev.txt << 'EOF'
pytest>=6.0.0  
black 
flake8   
EOF 

# Create completely new optimized Dockerfile.backend (fixes missing file issue)
echo "🐳 Creating fixed backend Dockerfile..."

cat > Dockerfile.backend << 'EOF' 
FROM python:3.9-slim

# Install system dependencies needed for Python packages compilation
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc postgresql-client git curl && \  
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app 

# Copy requirements first to leverage Docker layer caching 
COPY requirements-core.txt . 
RUN pip install --no-cache-dir -r requirements-core.txt

COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt  

# Copy project files  
COPY backend/ ./backend/

# Expose port 8001 (changed from default to avoid conflicts)
EXPOSE 8001 

# Run development server 
CMD ["python", "backend/manage.py", "runserver", "0.0.0.0:8001"]   
EOF

# Update docker-compose.yml with correct ports and context paths
echo "🔄 Updating docker-compose configuration..."

cat > docker-compose.yml << 'EOF'  
version: '3.9'

services:
  db:
    image: postgres:14-alpine 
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
      dockerfile: Dockerfile.backend  
    command: python backend/manage.py runserver 0.0.0.0:8001
    volumes:
      - ./backend:/app/backend
    ports:
      - "8001:8001"   
    environment:
      - DEBUG=1 
      - DATABASE_URL=postgresql://django_user:django_password@db:5432/stocktracker_db  
    depends_on:
      - db

  frontend:
    build:
      context: ./frontend
      dockerfile: ../Dockerfile.frontend    
    volumes:
      - ./frontend:/app/src 
      - /app/node_modules # Anonymous volume for node modules caching  
    ports:
      - "3001:3000"   
    environment:
      - REACT_APP_API_URL=http://localhost:8001
      - CHOKIDAR_USEPOLLING=true  

volumes:
  postgres_data: 
EOF

# Fix frontend Dockerfile path reference if needed  
if [ ! -f "Dockerfile.frontend" ]; then
    echo "⚠️ Frontend Dockerfile not found in root, checking subdirectory..."
    
    if [ -f "frontend/Dockerfile" ]; then   
        cp frontend/Dockerfile Dockerfile.frontend 
        sed -i '' 's|/app/node_modules||g' Dockerfile.frontend 2>/dev/null || true
    fi
fi

# Start the build process  
echo "🚀 Starting final docker-compose build..." 

# Clean up any existing containers to avoid conflicts   
docker-compose down 2>/dev/null || true  

# Build and start all services with optimized configuration 
if docker-compose up --build; then    
    echo ""
    echo "✅ FIXED BUILD COMPLETED SUCCESSFULLY!"  
    echo ""  
    echo "📊 Services now running:"     
    echo "- 🌐 Frontend: http://localhost:3001"      
    echo "- 🔧 Backend API: http://localhost:8001"
    echo "- 💾 Database: localhost:5432 (PostgreSQL)" 
    echo ""    
    echo "🔧 Useful commands:"   
    echo "- docker-compose logs -f  → View live logs"  
    echo "- docker-compose down     → Stop all services"
else      
    echo ""
    echo "❌ BUILD FAILED!"     
    # Attempt to restore original configuration on failure
    cp backups/requirements-original.txt requirements.txt 2>/dev/null || true    
    cp backups/docker-compose-original.yml docker-compose.yml 2>/dev/null || true  
    cp backups/Dockerfile-backend-original Dockerfile.backend 2>/dev/null || true   
    echo "🔄 Original files restored. Check error messages above."     
fi

echo "" 
echo "✨ Script completed."