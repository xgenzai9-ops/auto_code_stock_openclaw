"""
Demonstration of Vietnamese Stock Price Prediction API Usage
"""

import json

def demo_api_usage():
    """Show examples of using the prediction API."""
    
    print("Vietnamese Stock Analysis System - Prediction API Demo")
    print("=" * 55)
    
    # Example 1: Predict stock prices
    print("\n1. Predicting SSI.VN stock prices:")
    print("-" * 40)
    print("POST /api/predict/")
    print("Headers: Content-Type: application/json")
    request_data = {
        "symbol": "SSI.VN",
        "days_ahead": 30,
        "model_type": "transformer"
    }
    print("Body:")
    print(json.dumps(request_data, indent=2))
    
    example_response = {
        "symbol": "SSI.VN",
        "request_date": "2026-04-01T10:30:00Z",
        "days_ahead": 7,
        "model_type": "transformer",
        "accuracy_score": 0.85,
        "confidence_level": 0.95,
        "predictions": [
            {
                "date": "2026-04-02",
                "predicted_price": 31.25,
                "confidence_interval_lower": 78.23,
                "confidence_interval_upper": 82.17
            },
            {
                "date": "2026-04-09",
                "predicted_price": 34.12,
                "confidence_interval_lower": 50.15,
                "confidence_interval_upper": 95.78
            }
        ]
    }
    
    print("\nExpected Response:")
    print(json.dumps(example_response, indent=2))
    
    # Example 2: Compare model performance
    print("\n\n2. Comparing model performance for SSI.VN:")
    print("-" * 45)
    print("GET /api/compare/SSI.VN/")
    
    comparison_response = {
        "symbol": "SSI.VN",
        "comparison": {
            "rnn": {
                "mse": 1.2456,
                "mae": 0.7891,
                "r2_score": 0.32
            },
            "transformer": {
                "mse": 0.8765,
                "mae": 0.4567,
                "r2_score": 0.48
            }
        }
    }
    
    print("\nResponse:")
    print(json.dumps(comparison_response, indent=2))
    
    # Example 3: Train technical analysis models
    print("\n\n3. Training technical analysis models:")
    print("-" * 50)
    print("POST /api/train/")
    print("Headers: Content-Type: application/json")
    training_request = {
        "stocks": ["SSI.VN", "TRC.VN"],
        "days": 90
    }
    
    print("Body:")
    print(json.dumps(training_request, indent=2))
    
    training_response = {
        "status": "success",
        "message": "Models trained successfully for 2 stocks",
        "output": "Training completed for SSI.VN and TRC.VN..."
    }
    
    print("\nResponse:")
    print(json.dumps(training_response, indent=2))
    
    # Example 4: Get stock analysis data
    print("\n\n4. Getting technical analysis indicators:")
    print("-" * 50)
    print("GET /api/analysis/SSI.VN/")
    
    analysis_response = [
        {
            "date": "2026-03-30",
            "moving_average_14": 82.47,
            "rsi": 54.32,
            "macd_line": -9.23,
            "signal_line": -8.76
        }
    ]
    
    print("\nResponse:")
    print(json.dumps(analysis_response, indent=2))
    
    # Instructions for actual usage
    print("\n\n" + "=" * 50)
    print("INSTRUCTIONS FOR ACTUAL USAGE")
    print("=" * 50)
    print("1. Start the Django development server:")
    print("   python manage.py runserver")
    print("")
    print("2. Make API requests to the endpoints listed above")
    print("   (Note: You'll need to be authenticated)")
    print("")
    print("3. Use the web UI by running:")
    print("   cd frontend && npm start")
    
if __name__ == "__main__":
    demo_api_usage()