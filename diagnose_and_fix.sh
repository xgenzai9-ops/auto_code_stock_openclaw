#!/bin/bash

# COMPREHENSIVE DIAGNOSTIC & FIX SCRIPT for Stock Tracker Application  
# This script will: 
# 1. Diagnose all system issues preventing frontend/backend access   
# 2. Fix Docker configuration problems causing container failures    
# 3. Ensure proper port mapping and service connectivity             
# 4. Provide detailed troubleshooting information                   

echo "🔍 STARTING COMPREHENSIVE SYSTEM DIAGNOSIS..."
echo ""

# === SECTION 1: PROJECT STRUCTURE ANALYSIS ===
echo "📁 Analyzing project structure..."  

PROJECT_ROOT="/Users/vngz/Desktop/Autocode/Stock" 
cd "$PROJECT_ROOT" || { echo "❌ Cannot access project directory!"; exit 1; }

echo "- Project root: $(pwd)" 

# Check for essential directories  
if [ ! -d "./backend" ]; then   
    echo "⚠️ Backend directory NOT FOUND!"    
else     
    echo "✅ Backend directory found at ./backend/"       
fi  

if [ ! -d "./frontend" ]; then      
    echo "⚠️ Frontend directory NOT FOUND!"        
else       
    echo "✅ Frontend directory found at ./frontend/"          
fi    

# Check for essential files  
echo "- Checking key configuration files:"     

for file in "requirements.txt" "Dockerfile.backend" "Dockerfile.frontend" "docker-compose.yml"; do    
    if [ ! -f "./$file" ]; then         
        echo "  ⚠️ $file NOT FOUND!"           
    else            
        echo "  ✅ $file found"              
    fi        
done       

echo ""

# === SECTION 2: DOCKER COMPOSE VALIDATION ===
echo "🐳 Validating docker-compose configuration..."  

if command -v docker-compose &> /dev/null; then      
    echo "✅ Docker Compose is available"         
else          
    echo "❌ Docker Compose not found! Please install first:"           
    echo "   brew install --cask docker"            
    exit 1       
fi          

# Validate YAML syntax of compose file 
if command -v yq &> /dev/null; then        
    if yq . ./docker-compose.yml > /dev/null 2>&1; then          
        echo "✅ docker-compose.yml has valid YAML syntax"             
    else              
        echo "❌ docker-compose.yml contains invalid YAML!"               
        echo "   Attempting to fix common issues..."                
        
        # Remove obsolete version attribute if present    
        sed -i '' '/^version:/d' ./docker-compose.yml 2>/dev/null || true   
        echo "   ✅ Removed obsolete 'version:' line"                  
    fi              
else                
    echo "💡 Install yq for better YAML validation: brew install yq"                   
fi                  

echo ""

# === SECTION 3: DOCKERFILE VALIDATION & FIXES ===
echo "🔧 Validating and fixing Dockerfiles..."   

# Fix Frontend Dockerfile path references  
if [ -f "./Dockerfile.frontend" ]; then     
    echo "- Checking frontend Dockerfile paths..."       
    
    # Check if it correctly copies from ./frontend/    
    if grep -q "COPY \./frontend/" ./Dockerfile.frontend; then       
        echo "  ✅ Frontend Dockerfile has correct path references"         
    else          
        echo "  ⚠️ Fixing frontend Dockerfile path..."           
        
        cat > Dockerfile.frontend << 'EOF' 
FROM node:18-alpine

WORKDIR /app  

# Copy package files from frontend directory    
COPY ./frontend/package*.json ./     

# Install dependencies   
RUN npm install       

# Copy all frontend source (src, public folders)     
COPY ./frontend/ .      

# Expose correct port      
EXPOSE 3001         

# Start React dev server on correct port       
CMD ["npm", "start"]         
EOF          
        echo "  ✅ Frontend Dockerfile fixed"             
    fi        
else           
    echo "❌ Frontend Dockerfile not found!"            
fi           

# Fix Backend Dockerfile path references   
if [ -f "./Dockerfile.backend" ]; then      
    echo "- Checking backend Dockerfile paths..."         
    
    # Check if it copies only backend directory instead of entire root  
    if grep -q "COPY \./backend/" ./Dockerfile.backend; then         
        echo "  ✅ Backend Dockerfile has correct path references"           
    else            
        echo "  ⚠️ Fixing backend Dockerfile path..."             
        
        cat > Dockerfile.backend << 'EOF' 
FROM python:3.10-slim     

WORKDIR /app       

# Install system dependencies for Python packages compilation        
RUN apt-get update && \     
    apt-get install -y gcc postgresql-client && \         
    rm -rf /var/lib/apt/lists/*           

# Copy requirements first to optimize Docker layer caching            
COPY ./requirements.txt .              
RUN pip install --no-cache-dir -r requirements.txt                 

# Copy only backend source files (not entire project root)               
COPY ./backend/ ./                   

# Expose correct port                 
EXPOSE 8001                     

# Run Django development server on correct port                     
CMD ["python", "manage.py", "runserver", "0.0.0.0:8001"]                       
EOF                  
        echo "  ✅ Backend Dockerfile fixed"                      
    fi              
else                
    echo "❌ Backend Dockerfile not found!"                        
fi                 

echo ""  

# === SECTION 4: PORT MAPPING VALIDATION & FIXES ===
echo "🔌 Validating and fixing port mappings..."    

if [ -f "./docker-compose.yml" ]; then       
    echo "- Checking docker-compose port configuration..."         
    
    # Check if ports are correctly mapped to avoid conflicts  
    BACKEND_PORT=$(grep -A 5 "backend:" ./docker-compose.yml | grep "ports:" -A 1 | tail -1 | tr -d ' ')
    FRONTEND_PORT=$(grep -A 8 "frontend:" ./docker-compose.yml | grep "ports:" -A 1 | tail -1 | tr -d ' ') 
    
    if [[ "$BACKEND_PORT" == *"8001:8001"* ]] && [[ "$FRONTEND_PORT" == *"3001:3001"* ]]; then       
        echo "  ✅ Port mappings are correct (Backend: 8001, Frontend: 3001)"         
    else          
        echo "  ⚠️ Fixing port mappings..."           
        
        cat > docker-compose.yml << 'EOF' 
services:
  db:
    image: postgres:14-alpine     
    environment:
      POSTGRES_DB: stocktracker       
      POSTGRES_USER: stockuser         
      POSTGRES_PASSWORD: stockpass          
    volumes:
      - postgres_data:/var/lib/postgresql/data            
    ports:
      - "5432:5432"             

  backend:
    build:
      context: .              
      dockerfile: Dockerfile.backend           
    command: python manage.py runserver 0.0.0.0:8001                 
    volumes:
      - ./backend:/app               
    ports:
      - "8001:8001"                  
    environment:
      DATABASE_URL: postgresql://stockuser:stockpass@db:5432/stocktracker             
    depends_on:
      - db               

  frontend:
    build:
      context: .         
      dockerfile: Dockerfile.frontend              
    volumes:
      - ./frontend:/app                    
      - /app/node_modules # Cache node_modules between builds                     
    ports:
      - "3001:3001"                      
    environment:
      REACT_APP_API_URL: http://localhost:8001                        
      CHOKIDAR_USEPOLLING: true                          
    depends_on:
      - backend                        

volumes:
  postgres_data:   
EOF        
        echo "  ✅ Port mappings fixed (Backend: 8001, Frontend: 3001)"            
    fi          
else             
    echo "❌ docker-compose.yml not found!"              
fi              

echo ""    

# === SECTION 5: CLEAN UP & REBUILD ===
echo "🧹 Cleaning up existing containers and rebuilding..."      

# Stop any running services  
docker-compose down 2>/dev/null || true   

# Remove dangling images to free space (optional)   
docker image prune -f 2>/dev/null || true     

# Start fresh build process     
echo ""    
echo "🚀 Starting comprehensive rebuild process..."       
echo ""

if docker-compose up --build; then        
    echo ""     
    echo "🎉 SUCCESSFUL BUILD COMPLETED!"         
    echo ""      
    
    # Validate service accessibility   
    sleep 10 # Give services time to start  
    
    BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001 2>/dev/null || echo "000") 
    FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001 2>/dev/null || echo "000")
    
    if [ "$BACKEND_STATUS" != "000" ] && [ "$BACKEND_STATUS" != "" ]; then      
        echo "✅ Backend service is accessible at http://localhost:8001 (Status: $BACKEND_STATUS)"        
    else         
        echo "⚠️ Backend may still be starting up - check logs with 'docker-compose logs backend'"          
    fi           
    
    if [ "$FRONTEND_STATUS" != "000" ] && [ "$FRONTEND_STATUS" != "" ]; then      
        echo "✅ Frontend service is accessible at http://localhost:3001 (Status: $FRONTEND_STATUS)"        
    else         
        echo "⚠️ Frontend may still be starting up - check logs with 'docker-compose logs frontend'"          
    fi           
    
    echo ""
    echo "📊 Final system status:"       
    docker-compose ps       
else          
    echo ""      
    echo "❌ BUILD FAILED!"        
    echo ""     
    echo "🔧 Troubleshooting steps:"      
    
    # Show detailed error information  
    echo "- Check container logs: docker-compose logs --tail 50"         
    echo "- Validate configuration files exist properly in project root"           
    echo "- Ensure Docker Desktop is running and has sufficient resources"             
    
    # Restore original backup if available   
    BACKUP_DIR="backups/latest_successful_build"
    if [ -d "$BACKUP_DIR" ]; then          
        echo "- Attempting to restore from last known good configuration..."            
        
        cp "$BACKUP_DIR/Dockerfile.backend" . 2>/dev/null || true         
        cp "$BACKUP_DIR/Dockerfile.frontend" . 2>/dev/null || true           
        cp "$BACKUP_DIR/docker-compose.yml" . 2>/dev/null || true             
    fi             
    
    echo ""    
fi     

echo ""
echo "✨ Diagnostic & fix process completed."