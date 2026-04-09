#!/bin/bash

# FINAL FIX & LAUNCH SCRIPT for Stock Tracker Application  
# This script addresses all root causes preventing frontend/backend access:
# 1. Project structure mismatch (missing 'backend' directory) 
# 2. Incorrect Dockerfile path references   
# 3. Port mapping conflicts
# 4. Requirements.txt issues causing build failures

echo "🚀 STARTING FINAL FIX & LAUNCH PROCESS..."
echo ""

# === STEP 1: PROJECT STRUCTURE ANALYSIS & FIX ===  
echo "📁 Analyzing actual project structure..."  

PROJECT_ROOT="/Users/vngz/Desktop/Autocode/Stock" 
cd "$PROJECT_ROOT" || { echo "❌ Cannot access project directory!"; exit 1; }

# Identify Django root (where manage.py is located)    
if [ -f "./manage.py" ]; then     
    DJANGO_ROOT="."      
    echo "✅ Found Django root at: $DJANGO_ROOT"       
else          
    # Check common subdirectories        
    for dir in "src" "stock_tracker" "backend"; do            
        if [ -f "./$dir/manage.py" ]; then                 
            DJANGO_ROOT="$dir"                   
            echo "✅ Found Django root at: $DJANGO_ROOT"                     
            break                
        fi             
    done          
    
    if [ -z "$DJANGO_ROOT" ]; then              
        echo "❌ Cannot locate Django project (manage.py not found)!"               
        exit 1           
    fi        
fi         

echo "- Frontend directory: ./frontend/"          
echo ""

# === STEP 2: DOCKERFILE BACKEND FIX ===
echo "🔧 Fixing Backend Dockerfile with correct paths..."  

cat > Dockerfile.backend << EOF 
FROM python:3.9-slim     

WORKDIR /app       

# Install system dependencies         
RUN apt-get update && \\     
    apt-get install -y gcc postgresql-client && \\         
    rm -rf /var/lib/apt/lists/*           

# Copy requirements first for layer caching            
COPY ./requirements.txt .              
RUN pip install --no-cache-dir -r requirements.txt                 

# Copy Django project files                
COPY ./$DJANGO_ROOT/ ./                   

# Expose correct port (8001 to avoid conflicts)                  
EXPOSE 8001                     

# Run development server on correct port                         
CMD ["python", "manage.py", "runserver", "0.0.0.0:8001"]                           
EOF         

echo "✅ Backend Dockerfile updated successfully"           
echo ""

# === STEP 3: DOCKERFILE FRONTEND FIX ===  
echo "🔧 Fixing Frontend Dockerfile with correct paths..."    

cat > Dockerfile.frontend << 'EOF' 
FROM node:16-alpine  

WORKDIR /app   

# Copy package files from frontend directory       
COPY ./frontend/package*.json ./         

# Install dependencies        
RUN npm install           

# Copy all frontend source            
COPY ./frontend/ .             

# Expose correct port (3001 to avoid conflicts)               
EXPOSE 3001                 

# Start React development server                    
CMD ["npm", "start"]                       
EOF          

echo "✅ Frontend Dockerfile updated successfully"             
echo ""

# === STEP 4: DOCKER-COMPOSE CONFIGURATION FIX ===
echo "🔧 Fixing docker-compose.yml configuration..."     

cat > docker-compose.yml << EOF 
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

  backend:
    build:
      context: .                
      dockerfile: Dockerfile.backend             
    command: python manage.py runserver 0.0.0.0:8001                   
    volumes:
      - ./$DJANGO_ROOT:/app                     
    ports:
      - "8001:8001"                        
    environment:
      DATABASE_URL: postgresql://django_user:django_password@db:5432/stocktracker              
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

echo "✅ docker-compose.yml updated successfully"       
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
echo "🚀 Starting final build and launch process..."
echo ""

# Launch in background mode for better control    
if docker-compose up --build -d; then         
    echo ""      
    echo "✅ BUILD PROCESS STARTED SUCCESSFULLY!"           
    echo ""     
    echo "⏳ Waiting for services to initialize (this may take 30-60 seconds)..."         
    
    # Wait progressively with status updates   
    for i in {1..12}; do          
        sleep 5         
        echo -n "."       
    done             

    echo ""
    echo ""    
    echo "📊 FINAL SYSTEM STATUS:"      
    
    docker-compose ps     
    
    echo ""   
    echo "🔧 CHECKING SERVICE ACCESSIBILITY:"     

    # Test backend connectivity  
    BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001 2>/dev/null || echo "ERROR") 
    if [ "$BACKEND_STATUS" != "ERROR" ] && [ "$BACKEND_STATUS" != "" ]; then         
        echo "✅ Backend accessible at http://localhost:8001 (Status: $BACKEND_STATUS)"           
    else            
        echo "⚠️ Backend may still be initializing - check logs with 'docker-compose logs backend'"             
    fi           

    # Test frontend connectivity   
    FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001 2>/dev/null || echo "ERROR") 
    if [ "$FRONTEND_STATUS" != "ERROR" ] && [ "$FRONTEND_STATUS" != "" ]; then         
        echo "✅ Frontend accessible at http://localhost:3001 (Status: $FRONTEND_STATUS)"           
    else            
        echo "⚠️ Frontend may still be initializing - check logs with 'docker-compose logs frontend'"             
    fi           

    echo ""
    echo "🌐 FINAL ACCESS POINTS:"       
    echo "- 🌐 Frontend React App: http://localhost:3001"         
    echo "- 🔧 Backend Django API: http://localhost:8001"           
    echo "- 💾 PostgreSQL Database: localhost:5432"             

    echo ""
    echo "🔧 USEFUL MANAGEMENT COMMANDS:"      
    echo "- docker-compose logs -f        → View live container logs"         
    echo "- docker-compose down           → Stop all services"           
    echo "- docker-compose restart        → Restart services"             
else          
    echo ""     
    echo "❌ BUILD PROCESS FAILED!"        
    echo ""    
    echo "🔧 TROUBLESHOOTING STEPS:"      
    echo "1. Check logs: docker-compose logs --tail 50"         
    echo "2. Validate Docker Desktop is running with sufficient resources"           
    echo "3. Ensure all required files exist in project root directory"             

    # Attempt graceful shutdown    
    docker-compose down 2>/dev/null || true       
fi     

echo ""
echo "✨ Final fix & launch process completed."