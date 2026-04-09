#!/bin/bash

# ULTIMATE FIX & LAUNCH SCRIPT for Stock Tracker Application  
# This script handles the complex dual-component architecture:
# 1. AI Prediction System (src/) with FastAPI backend
# 2. Stock Tracking Dashboard (stock_tracker/) with Django backend + React frontend  

echo "🚀 STARTING ULTIMATE FIX & LAUNCH PROCESS..."
echo ""

# === STEP 1: PROJECT ARCHITECTURE ANALYSIS ===  
echo "📁 Analyzing complex dual-component project structure..."  

PROJECT_ROOT="/Users/vngz/Desktop/Autocode/Stock" 
cd "$PROJECT_ROOT" || { echo "❌ Cannot access project directory!"; exit 1; }

# Component 1: AI Prediction System (FastAPI)
AI_SYSTEM="src"
if [ -d "./$AI_SYSTEM" ]; then     
    echo "✅ Found AI Prediction System at: ./$AI_SYSTEM/"       
else          
    echo "❌ AI Prediction System not found!"              
    exit 1           
fi         

# Component 2: Stock Tracking Dashboard (Django)
STOCK_TRACKER="stock_tracker"
if [ -d "./$STOCK_TRACKER" ]; then     
    echo "✅ Found Stock Tracking Dashboard at: ./$STOCK_TRACKER/"       
else          
    echo "❌ Stock Tracking Dashboard not found!"              
    exit 1           
fi         

echo "- Frontend React App: ./$STOCK_TRACKER/frontend/"          
echo ""

# === STEP 2: DOCKERFILE AI SYSTEM FIX ===
echo "🔧 Creating AI System Dockerfile..."  

cat > Dockerfile.ai << 'EOF' 
FROM python:3.9-slim     

WORKDIR /app       

# Install system dependencies         
RUN apt-get update && \     
    apt-get install -y gcc postgresql-client git && \         
    rm -rf /var/lib/apt/lists/*           

# Copy requirements first for layer caching            
COPY ./requirements.txt .              
RUN pip install --no-cache-dir -r requirements.txt                 

# Copy AI system files                
COPY ./src/ ./                   

# Expose correct port (8002 to avoid conflicts)                  
EXPOSE 8002                     

# Run FastAPI development server                         
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8002"]                           
EOF         

echo "✅ AI System Dockerfile created successfully"           
echo ""

# === STEP 3: DOCKERFILE STOCK TRACKER FIX ===  
echo "🔧 Fixing Stock Tracker Dockerfiles..."    

# Backend Dockerfile
cat > Dockerfile.stock-backend << 'EOF'
FROM python:3.9-slim     

WORKDIR /app       

# Install system dependencies         
RUN apt-get update && \     
    apt-get install -y gcc postgresql-client && \         
    rm -rf /var/lib/apt/lists/*           

# Copy requirements first for layer caching            
COPY ./requirements.txt .              
RUN pip install --no-cache-dir -r requirements.txt                 

# Copy Django project files                
COPY ./stock_tracker/ ./                   

# Expose correct port (8001 to avoid conflicts)                  
EXPOSE 8001                     

# Run development server on correct port                         
CMD ["python", "manage.py", "runserver", "0.0.0.0:8001"]                           
EOF         

echo "✅ Stock Tracker Backend Dockerfile created successfully"           

# Frontend Dockerfile
cat > Dockerfile.stock-frontend << 'EOF' 
FROM node:16-alpine  

WORKDIR /app   

# Copy package files from frontend directory       
COPY ./stock_tracker/frontend/package*.json ./         

# Install dependencies        
RUN npm install           

# Copy all frontend source            
COPY ./stock_tracker/frontend/ .             

# Expose correct port (3001 to avoid conflicts)               
EXPOSE 3001                 

# Start React development server                    
CMD ["npm", "start"]                       
EOF          

echo "✅ Stock Tracker Frontend Dockerfile created successfully"             
echo ""

# === STEP 4: DOCKER-COMPOSE CONFIGURATION FIX ===
echo "🔧 Creating comprehensive docker-compose.yml..."     

cat > docker-compose.yml << 'EOF' 
version: '3.8'  

services:
  db:
    image: postgres:13-alpine      
    environment:
      POSTGRES_DB: stocktracker        
      POSTGRES_USER: django_user          
      POSTGRES_PASSWORD: django_password           
    volumes:
      - postgres_data:/var/lib/postgresql/data             
    ports:
      - "5432:5432"               

  ai-system:
    build:
      context: .                
      dockerfile: Dockerfile.ai             
    command: uvicorn api.main:app --host 0.0.0.0 --port 8002                   
    volumes:
      - ./src:/app/src                     
    ports:
      - "8002:8002"                        
    environment:
      DATABASE_URL: postgresql://django_user:django_password@db:5432/stocktracker              
    depends_on:
      - db                 

  stock-backend:
    build:
      context: .           
      dockerfile: Dockerfile.stock-backend                
    command: python manage.py runserver 0.0.0.0:8001                   
    volumes:
      - ./stock_tracker:/app                     
    ports:
      - "8001:8001"                        
    environment:
      DATABASE_URL: postgresql://django_user:django_password@db:5432/stocktracker              
    depends_on:
      - db                 

  stock-frontend:
    build:
      context: .           
      dockerfile: Dockerfile.stock-frontend                
    volumes:
      - ./stock_tracker/frontend:/app                          
      - /app/node_modules # Cache node_modules between builds                           
    ports:
      - "3001:3001"                            
    environment:
      REACT_APP_API_URL: http://localhost:8001                              
      CHOKIDAR_USEPOLLING: true                                
    depends_on:
      - stock-backend                            

volumes:
  postgres_data:     
EOF      

echo "✅ Comprehensive docker-compose.yml created successfully"       
echo ""

# === STEP 5: REQUIREMENTS.TXT CLEANUP ===
echo "🧹 Cleaning up requirements.txt..."       

# Backup original for reference   
cp requirements.txt requirements.txt.backup 2>/dev/null || true     

# Create clean requirements without frontend JS packages  
grep -v -E "(chart\.js|react-chartjs-2)" requirements.txt > requirements.txt.clean    
mv requirements.txt.clean requirements.txt      

echo "✅ Removed frontend JavaScript packages from backend requirements"         
echo ""

# === STEP 6: CLEAN UP & REBUILD ===
echo "🧹 Cleaning up existing containers..."         

docker-compose down 2>/dev/null || true        
docker image prune -f 2>/dev/null || true       

echo ""
echo "🚀 Starting ultimate build and launch process..."
echo ""

# Launch in background mode for better control    
if docker-compose up --build -d; then         
    echo ""      
    echo "✅ ULTIMATE BUILD PROCESS STARTED SUCCESSFULLY!"           
    echo ""     
    echo "⏳ Waiting for services to initialize (this may take 60-120 seconds)..."         
    
    # Wait progressively with status updates   
    for i in {1..30}; do          
        sleep 4         
        echo -n "."       
    done             

    echo ""
    echo ""    
    echo "📊 FINAL SYSTEM STATUS:"      
    
    docker-compose ps     
    
    echo ""   
    echo "🔧 CHECKING SERVICE ACCESSIBILITY:"     

    # Test stock backend connectivity  
    STOCK_BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001 2>/dev/null || echo "ERROR") 
    if [ "$STOCK_BACKEND_STATUS" != "ERROR" ] && [ "$STOCK_BACKEND_STATUS" != "" ]; then         
        echo "✅ Stock Tracking Backend accessible at http://localhost:8001 (Status: $STOCK_BACKEND_STATUS)"           
    else            
        echo "⚠️ Stock Backend may still be initializing - check logs with 'docker-compose logs stock-backend'"             
    fi           

    # Test AI system connectivity   
    AI_SYSTEM_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8002 2>/dev/null || echo "ERROR") 
    if [ "$AI_SYSTEM_STATUS" != "ERROR" ] && [ "$AI_SYSTEM_STATUS" != "" ]; then         
        echo "✅ AI Prediction System accessible at http://localhost:8002 (Status: $AI_SYSTEM_STATUS)"           
    else            
        echo "⚠️ AI System may still be initializing - check logs with 'docker-compose logs ai-system'"             
    fi           

    # Test frontend connectivity   
    FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001 2>/dev/null || echo "ERROR") 
    if [ "$FRONTEND_STATUS" != "ERROR" ] && [ "$FRONTEND_STATUS" != "" ]; then         
        echo "✅ Stock Tracking Frontend accessible at http://localhost:3001 (Status: $FRONTEND_STATUS)"           
    else            
        echo "⚠️ Frontend may still be initializing - check logs with 'docker-compose logs stock-frontend'"             
    fi           

    echo ""
    echo "🌐 FINAL ACCESS POINTS:"       
    echo "- 🌐 Stock Tracking Dashboard: http://localhost:3001"         
    echo "- 🔧 Stock Tracking Backend API: http://localhost:8001"           
    echo "- 🤖 AI Prediction System API: http://localhost:8002"
    echo "- 💾 PostgreSQL Database: localhost:5432"             

    echo ""
    echo "🔧 USEFUL MANAGEMENT COMMANDS:"      
    echo "- docker-compose logs -f        → View live container logs"         
    echo "- docker-compose down           → Stop all services"           
    echo "- docker-compose restart        → Restart services"             

else          
    echo ""     
    echo "❌ ULTIMATE BUILD PROCESS FAILED!"        
    echo ""    
    echo "🔧 TROUBLESHOOTING STEPS:"      
    echo "1. Check logs: docker-compose logs --tail 50"         
    echo "2. Validate Docker Desktop is running with sufficient resources"           
    echo "3. Ensure all required files exist in project root directory"             

    # Attempt graceful shutdown    
    docker-compose down 2>/dev/null || true       
fi     

echo ""
echo "✨ Ultimate fix & launch process completed."