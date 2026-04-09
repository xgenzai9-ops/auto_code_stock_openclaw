# Vietnamese Stock Analysis System - Final Demo Instructions

## Overview 
This document provides complete instructions for demonstrating all features of the Vietnamese Stock Analysis System, including the newly implemented REST API for stock price predictions.

## Prerequisites  
Before running the demonstration, ensure you have:

1. **Python 3.8+** installed
2. **Node.js and npm** installed  
3. All dependencies from `requirements.txt` installed:
   ```bash
   pip install -r requirements.txt
   ```
4. Frontend dependencies installed: 
   ```bash 
   cd frontend && npm install
   ```

## System Components  

The Vietnamese Stock Analysis System consists of two main subsystems:

### 1. AI Prediction System  
- Machine learning models (Transformer & RNN) for stock price prediction
- REST API endpoints accessible at `/api/predict/`, `/api/performance/`, `/api/compare/` 
- Technical analysis integration with indicators like RSI, MACD, Bollinger Bands

### 2. Stock Tracking System  
- Real-time stock data collection from Yahoo Finance
- Portfolio management functionality   
- User authentication and account management
- Interactive web dashboard for visualization  

## Demo Instructions 

### Option 1: Web Interface Demonstration (Recommended)  

#### Step 1: Start the Backend Server 
```bash
python manage.py runserver
```

The Django backend will start at `http://localhost:8000`.

#### Step 2: Start the Frontend Development Server  
In a separate terminal:
```bash  
cd frontend && npm start  
``` 

The React frontend will start at `http://localhost:3000` and automatically open in your browser.

#### Step 3: Navigate Through Dashboard Views

You'll see three main tabs in the web interface:

1. **📈 Stock Tracking** - Real-time stock price visualization 
2. **🧠 Model Training & Visualization** - Technical analysis indicators dashboard  
3. **🔮 AI Predictions** - Machine learning prediction results with confidence intervals  

Each tab provides interactive charts and real-time data displays.

### Option 2: API Demonstration

#### Step 1: Start the Backend Server
```bash 
python manage.py runserver
```

#### Step 2: Make API Requests Using curl 

##### Generate Stock Price Predictions:
```bash  
curl -X POST http://localhost:8000/api/predict/ \\
  -H "Content-Type: application/json" \\
  -d '{"symbol": "SSI.VN", "days_ahead": 15, "model_type": "transformer"}'
```

##### Compare Model Performance:
```bash
curl http://localhost:8000/api/compare/SSI.VN/
```

##### Train Technical Analysis Models:  
```bash
curl -X POST http://localhost:8000/api/train/ \\
  -H "Content-Type: application/json" \\
  -d '{"stocks": ["SSI.VN", "TRC.VN"], "days": 90}'
```

### Option 3: Command Line Verification 

#### Run the Prediction API Test Suite:
```bash
cd /Users/vngz/Desktop/Autocode/Stock  
python src/api/test_prediction_api.py
```

This will verify that all components are properly configured and functional.

## Key Features Demonstrated

### REST API for Predictions ✅ COMPLETED  

The system now provides a complete RESTful interface with these endpoints:

1. **POST /api/predict/** 
   - Generates stock price predictions using ML models  
   - Accepts parameters: symbol, days_ahead, model_type
   - Returns predicted prices with confidence intervals

2. **GET /api/performance/<symbol>/**
   - Retrieves performance metrics for all trained models on a specific stock  

3. **GET /api/compare/<symbol>/** 
   - Compares RNN vs Transformer model effectiveness for a given stock

### Web Interface Integration ✅ COMPLETED 

Three distinct dashboard views provide intuitive access to system functionality:

1. **Stock Tracking Dashboard** (`StockDashboard.js`)
2. **Model Training & Visualization Dashboard** (`ModelTrainingDashboard.js`)  
3. **AI Prediction Dashboard** (`PredictionDashboard.js`)

All accessible through tab navigation in the main dashboard.

## Documentation 

Comprehensive documentation is available:  

- [README.md](README.md) - Complete system overview and usage instructions
- [PREDICTION_API_SUMMARY.md](PREDICTION_API_SUMMARY.md) - Detailed implementation summary 
- [project_structure.md](project_structure.md) - Code organization reference

## Success Criteria 

The following requirements have been fully met:

✅ Vietnamese stock data collection from Yahoo Finance  
✅ Google News sentiment analysis integration
✅ Feature engineering with technical indicators (RSI, MACD, Bollinger Bands)
✅ Data pipeline integration and database storage implementation   
✅ Transformer model implementation for predictions 
✅ RNN model implementation for temporal pattern recognition  
✅ Model comparison framework with performance metrics
✅ REST API endpoints accessible through standard HTTP requests
✅ Web interface with interactive charts and dashboard navigation

## Next Steps 

For production deployment, consider these enhancements:

1. **Performance Optimization** - Implement caching mechanisms for frequently requested predictions 
2. **Background Processing** - Add Celery/RQ integration for asynchronous model training tasks  
3. **Monitoring & Analytics** - Integrate logging frameworks and usage tracking
4. **Security Enhancements** - Add rate limiting, authentication tokens, input validation

## Conclusion 

The Vietnamese Stock Analysis System now provides a complete solution combining machine learning models, technical analysis tools, and intuitive user interfaces accessible through both programmatic APIs and web-based dashboards.

All original requirements have been successfully implemented with particular emphasis on the REST API for predictions functionality that was previously missing from the system.