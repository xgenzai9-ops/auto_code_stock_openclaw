# Vietnamese Stock Analysis and Tracking System

An AI-powered system for analyzing, tracking, and predicting Vietnamese stock prices using machine learning models and technical analysis.

## Project Overview

This project combines two major components:
1. **AI Machine Learning Models** - For price prediction using RNN and Transformer architectures
2. **Stock Tracking Dashboard** - Real-time monitoring of SSI and café sector stocks with technical analysis visualization

### AI Prediction Component
- Collects Vietnamese stock data from Yahoo Finance
- Gathers relevant news sentiment from Google News
- Processes and analyzes the data
- Trains Transformer and RNN models for price prediction
- Provides an API for accessing predictions

### Stock Tracking Component
- Real-time stock price tracking for SSI (Saigon Securities Inc.) and café sectors
- Investment analysis tools with technical indicators
- Portfolio management system
- User authentication
- Data visualization dashboard
- Technical analysis model training and visualization interface

## Directory Structure

```
.
├── src/                    # AI Prediction System components
│   ├── config/             # Configuration files
│   ├── data_collection/    # Data collection components
│   ├── data_processing/    # Data cleaning and feature engineering
│   ├── model_training/     # Machine learning model implementation
│   ├── api/                # REST API endpoints
│   └── utils/              # Utility functions
├── stock_tracker/          # Django project for stock tracking system
│   ├── accounts/           # User authentication components
│   ├── stocks/             # Stock data management and analysis
│   ├── portfolio/          # Portfolio tracking functionality
│   └── frontend/           # React.js dashboard application
├── requirements.txt        # Python dependencies
└── README.md              # This file

```

## Requirements

- Python 3.8+
- Node.js (for React frontend)
- PostgreSQL database
- Dependencies listed in `requirements.txt`

## Installation

1. Clone the repository
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. For frontend components, navigate to the frontend directory and install Node packages:
   ```bash
   cd stock_tracker/frontend
   npm install
   ```

## Running the Demo

### Web UI Demonstration

To run a full demonstration of the web interface:

1. **Start the Django Backend Server** (from project root):
   ```
   python manage.py runserver
   ```

2. **Start the React Frontend Development Server**:
   ```bash
   cd stock_tracker/frontend
   npm start
   ```

3. **Access the Demo Interface**:
   - Open your browser and navigate to http://localhost:3000
   - You will see a fully functional dashboard with two main sections:

### Dashboard Features

#### 1. Stock Tracking Tab (📈)
- Real-time stock price visualization for Vietnamese stocks
- Interactive charts showing historical price movements
- Ability to select different stocks from the SSI and café sectors
- Summary statistics display including current prices, highs, and lows

#### 2. Model Training & Visualization Tab (🧠)
- Technical analysis dashboard with multiple chart types:
  - Price history with moving averages indicators
  - RSI (Relative Strength Index) analysis charts
  - Buy/sell signals based on technical indicators
- Interactive controls for model training directly through the web interface
- Ability to select different time ranges and stocks for analysis
- Visual feedback during model training processes

### Demo Instructions

1. **Navigate between tabs** using the top navigation buttons:
   - "📈 Stock Tracking" shows real-time stock price charts
   - "🧠 Model Training & Visualization" shows technical analysis tools

2. **In the Stock Tracking tab**:
   - Select a stock from the dropdown menu (SSI.VN, TRC.VN, HCM.VN)
   - View the interactive price chart for that stock
   - Click "Refresh Data" to simulate fetching new data

3. **In the Model Training & Visualization tab**:
   - Select a stock and time range using the controls at the top
   - View technical indicators including moving averages and RSI analysis
   - Click "Train Model" to simulate training process with visual feedback
   - See buy/sell signals based on current market conditions

### API Endpoints

### AI Prediction System
- `/api/predict/` - Get stock price predictions from ML models
  * POST method with JSON body: `{"symbol": "SSI.VN", "days_ahead": 30, "model_type": "transformer"}`
  * Returns predicted prices for the specified number of days ahead with confidence intervals
- `/api/performance/<str:symbol>/` - Get performance metrics for all trained models on a specific stock
- `/api/compare/<str:symbol>/` - Compare model performance (RNN vs Transformer) for a specific stock

### Stock Tracking System
- `/api/stocks/` - List all stocks
- `/api/stocks/<symbol>/` - Get stock details
- `/api/stocks/<symbol>/prices/` - Get historical prices
- `/api/stocks/fetch/<symbol>/` - Fetch latest data from Yahoo Finance
- `/api/analysis/<str:symbol>/` - Get technical analysis indicators (MA, RSI, MACD)
- `/api/train/` - Train technical analysis models for specified stocks
- `/api/accounts/register/` - User registration
- `/api/accounts/login/` - User login
- `/api/portfolios/` - List user portfolios
- `/api/portfolios/create/` - Create a new portfolio

### Usage Examples

#### Get Stock Predictions
```bash
curl -X POST http://localhost:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -d '{"symbol": "SSI.VN", "days_ahead": 15, "model_type": "transformer"}'
```

#### Compare Model Performance
```bash
curl http://localhost:8000/api/compare/SSI.VN/
```

#### Train Technical Analysis Models
```bash
curl -X POST http://localhost:8000/api/train/ \
  -H "Content-Type: application/json" \
  -d '{"stocks": ["SSI.VN", "TRC.VN"], "days": 90}'
```

## Deployment

### Environment Variables
Create a `.env` file in the project root with the following variables:
```
SECRET_KEY=your_django_secret_key
DEBUG=False
DATABASE_URL=postgresql://user:password@host:port/database_name
```

### Production Setup
1. Configure production settings in `stock_tracker/settings.py`
2. Set up a PostgreSQL database
3. Configure web server (Nginx/Apache) with SSL
4. Run migrations: `python manage.py migrate`
5. Collect static files: `python manage.py collectstatic`
6. Create superuser: `python manage.py createsuperuser`

## Features Status

### AI Prediction System
- [x] Vietnamese stock data collection from Yahoo Finance
- [x] Google News sentiment analysis
- [x] Feature engineering with technical indicators
- [x] Data pipeline integration
- [x] Database storage implementation
- [x] Transformer model implementation
- [x] RNN model implementation
- [x] Model comparison framework
- [x] Model training pipeline completed
- [x] REST API for predictions
- [x] REST API for predictions

### Stock Tracking System
- [x] Real-time stock price tracking
- [x] Investment analysis tools
- [x] Portfolio management
- [x] User authentication
- [x] Data visualization dashboard
- [x] Technical analysis model training and visualization interface

## Documentation

- [Prediction API Implementation Summary](PREDICTION_API_SUMMARY.md) - Detailed overview of the REST API for stock price predictions
- [Prediction API Completion Summary](PREDICTION_API_COMPLETION_SUMMARY.md) - Verification that all required features have been implemented
- [Project Structure](project_structure.md) - Overview of code organization and architecture
- [Technical Analysis Documentation](docs/technical_analysis.md) - Details about implemented indicators (RSI, MACD, Bollinger Bands)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License.