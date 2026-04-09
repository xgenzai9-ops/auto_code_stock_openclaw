"""
Demonstration script for using the AI stock price prediction API.
"""

import requests
import json

def demo_prediction_api():
    """Demonstrate how to use the prediction API."""
    
    print("Vietnamese Stock Price Prediction API Demo")
    print("=" * 50)
    
    # Example 1: Predict SSI stock prices using Transformer model
    print("\n1. Predicting SSI.VN prices with Transformer model:")
    payload = {
        "symbol": "SSI.VN",
        "days_ahead": 15,
        "model_type": "transformer"
    }
    
    # In a real application, you would make an HTTP request to:
    # response = requests.post('http://localhost:8000/api/predict/', json=payload)
    
    # For demonstration purposes, we'll show what the payload looks like
    print("Request payload:")
    print(json.dumps(payload, indent=2))
    
    print("\nExpected response format:")
    example_response = {
        "symbol": "SSI.VN",
        "request_date": "2026-03-30T14:30:00.123456",
        "days_ahead": 7,
        "model_type": "transformer",
        "accuracy_score": 0.85,
        "confidence_level": 0.95,
        "predictions": [
            {
                "date": "2026-01-01T00:00:00",
                "predicted_price": 32.45,
                "confidence_interval_lower": 78.23,
                "confidence_interval_upper": 82.17
            },
            {
                "date": "2026-01-02T00:00:00",
                "predicted_price": 34.12,
                "confidence_interval_lower": 80.15,
                "confidence_interval_upper": 95.78
            }
        ]
    }
    print(json.dumps(example_response, indent=2))
    
    # Example 2: Predict with RNN model for a different stock
    print("\n2. Predicting TRC.VN prices with RNN model:")
    payload_rnn = {
        "symbol": "TRC.VN",
        "days_ahead": 7,
        "model_type": "rnn"
    }
    
    print("Request payload:")
    print(json.dumps(payload_rnn, indent=2))
    
    # Example 3: Compare models for a stock
    print("\n3. Comparing model performance for SSI.VN:")
    print("GET http://localhost:8000/api/compare/SSI.VN/")
    
    example_comparison = {
        "symbol": "SSI.VN",
        "comparison": {
            "rnn": {
                "mse": 1.2456,
                "mae": 3.7891,
                "r2_score": 0.78
            },
            "transformer": {
                "mse": 0.8765,
                "mae": 2.4567,
                "r2_score": 0.85
            }
        }
    }
    
    print("Expected response:")
    print(json.dumps(example_comparison, indent=2))
    
    # Example 4: Get model performance details
    print("\n4. Getting detailed model performance for TRC.VN:")
    print("GET http://localhost:8000/api/performance/TRC.VN/")
    
    example_performance = [
        {
            "model_type": "rnn",
            "symbol": "TRC.VN",
            "mse": 1.5678,
            "mae": 4.1234,
            "r2_score": 0.92,
            "last_trained": "2026-03-30T10:15:30"
        },
        {
            "model_type": "transformer",
            "symbol": "TRC.VN",
            "mse": 0.9876,
            "mae": 4.5678,
            "r2_score": 0.88,
            "last_trained": "2026-03-15T14:22:45"
        }
    ]
    
    print("Expected response:")
    print(json.dumps(example_performance, indent=2))
    
    # Instructions for actual usage
    print("\n" + "=" * 50)
    print("INSTRUCTIONS FOR ACTUAL USAGE:")
    print("=" * 50)
    print("1. Start the Django development server:")
    print("   python manage.py runserver")
    print("")
    print("2. Make API requests to the endpoints:")
    print("   POST /api/predict/ - Get stock price predictions")
    print("   GET /api/performance/<symbol>/ - Model performance details")
    print("   GET /api/compare/<symbol>/ - Compare model types")
    print("")
    print("3. Example curl commands:")
    print('   curl -X POST http://localhost:8000/api/predict/ \\')
    print('        -H "Content-Type: application/json" \\')
    print('        -d \'{"symbol": "SSI.VN", "days_ahead": 10}\'')
    print("")
    print("4. The API will automatically train models if needed")
    print("   and return predictions with confidence intervals.")

if __name__ == "__main__":
    demo_prediction_api()