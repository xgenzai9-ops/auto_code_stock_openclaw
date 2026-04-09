#!/bin/bash

# COMPREHENSIVE SYSTEM DIAGNOSTICS for Stock Tracker Application  
# This script provides detailed analysis of all running services and connectivity  

echo "🔍 STARTING COMPREHENSIVE SYSTEM DIAGNOSTICS..."
echo ""

# === SECTION 1: DOCKER ENVIRONMENT CHECK ===
echo "🐳 Checking Docker environment..."  

if ! command -v docker &> /dev/null; then     
    echo "❌ Docker is not installed or not in PATH"      
    exit 1   
fi    

if ! command -v docker-compose &> /dev/null; then        
    echo "❌ Docker Compose is not installed or not in PATH"         
    exit 1    
fi     

echo "✅ Docker and Docker Compose are available"
DOCKER_VERSION=$(docker --version)  
COMPOSE_VERSION=$(docker-compose --version)   
echo "- $DOCKER_VERSION"     
echo "- $COMPOSE_VERSION"      
echo ""

# === SECTION 2: PROJECT STRUCTURE VALIDATION ===
echo "📁 Validating project structure..."   

PROJECT_ROOT="/Users/vngz/Desktop/Autocode/Stock"    
cd "$PROJECT_ROOT" || { echo "❌ Cannot access project directory!"; exit 1; }    

REQUIRED_DIRS=("src" "stock_tracker" "stock_tracker/frontend")     
for dir in "${REQUIRED_DIRS[@]}"; do         
    if [ ! -d "./$dir" ]; then              
        echo "❌ Required directory missing: ./$dir/"               
        exit 1           
    else            
        echo "✅ Found required directory: ./$dir/"             
    fi        
done         

REQUIRED_FILES=("Dockerfile.ai" "Dockerfile.stock-backend" "Dockerfile.stock-frontend" "docker-compose.yml")     
for file in "${REQUIRED_FILES[@]}"; do          
    if [ ! -f "./$file" ]; then               
        echo "❌ Required configuration file missing: $file"                
        exit 1            
    else             
        echo "✅ Found required file: $file"              
    fi         
done          

echo ""

# === SECTION 3: DOCKER CONTAINER STATUS ANALYSIS ===
echo "📊 Analyzing Docker container status..."    

# Stop any existing services to get clean state   
docker-compose down 2>/dev/null || true     

# Start services in detached mode    
if docker-compose up -d; then         
    echo "✅ Services started successfully"           
else          
    echo "❌ Failed to start services!"             
    echo ""     
    echo "🔧 Checking detailed error information:"       
    docker-compose logs --tail 20        
    exit 1   
fi    

echo ""
echo "⏳ Waiting for containers to initialize (60 seconds)..."     

# Progressive wait with status updates    
for i in {1..15}; do         
    sleep 4        
    echo -n "."      
done             

echo ""  
echo ""

# Detailed container status check   
echo "📋 Container Status Report:"     
docker-compose ps --all       

echo ""
echo "🔧 Service Health Check:"     

SERVICES=("ai-system" "stock-backend" "stock-frontend")    
for service in "${SERVICES[@]}"; do         
    STATUS=$(docker-compose ps --filter "Name=${service}" --format "table {{.Status}}" | tail -1)   
    if [[ "$STATUS" == *"Up"* ]]; then              
        echo "✅ $service: Running ($STATUS)"               
    else            
        echo "⚠️ $service: Not running properly ($STATUS)"             
         
        # Show last 20 lines of logs for troubleshooting      
        echo "   🔍 Recent logs:"          
        docker-compose logs --tail 10 "$service"           
    fi       
done         

echo ""

# === SECTION 4: PORT CONNECTIVITY TEST ===
echo "🔌 Testing port connectivity..."    

PORTS=(3001 8001 8002)   
SERVICES=("Stock Frontend (React)" "Stock Backend (Django API)" "AI System (FastAPI)")  

for i in "${!PORTS[@]}"; do      
    PORT=${PORTS[$i]}       
    SERVICE_NAME="${SERVICES[$i]}"         
    
    # Test connection with curl    
    RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 5 "http://localhost:$PORT" 2>/dev/null || echo "ERROR")  
      
    if [ "$RESPONSE" != "ERROR" ] && [ "$RESPONSE" != "" ]; then          
        echo "✅ $SERVICE_NAME is accessible at http://localhost:$PORT (Status: $RESPONSE)"           
    else         
        echo "❌ $SERVICE_NAME NOT accessible at http://localhost:$PORT"           
        
        # Check if port is actually bound by any container   
        CONTAINER_COUNT=$(docker-compose port "$SERVICE_NAME" "$PORT" 2>/dev/null | wc -l | tr -d ' ')    
        if [ "$CONTAINER_COUNT" -gt 0 ]; then              
            echo "   ⚠️ Port mapped but service may still be starting up..."               
        else            
            echo "   ❌ No container is bound to port $PORT!"             
        fi          
    fi       
done         

echo ""

# === SECTION 5: RESOURCE USAGE ANALYSIS ===
echo "📊 Analyzing resource usage..."     

# Check disk space   
AVAILABLE_SPACE=$(df -h . | awk 'NR==2 {print $4}')  
echo "- Available disk space: $AVAILABLE_SPACE"       

# Check memory usage by containers    
if command -v docker stats &> /dev/null; then        
    echo "- Container resource usage (sample):"         
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" 2>/dev/null || true          
else      
    echo "- Cannot check container resources (docker stats not available)"       
fi       

echo ""

# === SECTION 6: RECOMMENDATIONS & TROUBLESHOOTING ===
echo "💡 Recommendations:"     

# Check if any services failed to start   
FAILED_SERVICES=0    
for service in "${SERVICES[@]}"; do         
    STATUS=$(docker-compose ps --filter "Name=${service}" --format "table {{.Status}}" | tail -1)   
    if [[ ! "$STATUS" == *"Up"* ]]; then              
        ((FAILED_SERVICES++))           
    fi       
done         

if [ $FAILED_SERVICES -gt 0 ]; then          
    echo "- ⚠️ $FAILED_SERVICES service(s) failed to start. Check logs with:"            
    echo "   docker-compose logs --tail 50"             
    echo ""     
fi      

# Suggest cleanup if needed   
RUNNING_CONTAINERS=$(docker ps -q | wc -l | tr -d ' ')    
if [ "$RUNNING_CONTAINERS" -gt 10 ]; then         
    echo "- 🧹 High number of running containers detected. Consider cleaning up with:"           
    echo "   docker system prune -f"             
fi       

echo ""
echo "🔧 Useful management commands:"      
echo "- docker-compose logs -f        → View live container logs"       
echo "- docker-compose down           → Stop all services"        
echo "- docker-compose restart        → Restart services"         
echo "- docker-compose up --build     → Rebuild and start services"          

echo ""
echo "✨ Diagnostics completed."