"""
Test script for the prediction API.
"""

import sys
import os

# Add project root to path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.api.models import PredictionRequest
from src.api.prediction_handler import prediction_handler

def test_prediction_api():
    """Test the prediction API with a sample request."""
    
    print("Testing AI Stock Price Prediction API...")
    print("=" * 50)
    
    # Create a simple prediction request for SSI stock
    request = PredictionRequest(
        symbol="SSI.VN",
        days_ahead=10,
        model_type="transformer"
    )
    
    try:
        print(f"Generating predictions for {request.symbol}...")
        print(f"Model type: {request.model_type}")
        print(f"Days ahead: {request.days_ahead}")
        
        # Generate predictions
        response = prediction_handler.predict(request)
        
        print("\nPrediction Results:")
        print("-" * 30)
        print(f"Symbol: {response.symbol}")
        print(f"Model Type: {response.model_type}")
        print(f"Accuracy Score: {response.accuracy_score:.2%}")
        print(f"Confidence Level: {response.confidence_level:.0%}")
        
        print("\nPredicted Prices:")
        for i, prediction in enumerate(response.predictions[:5]):  # Show first 5 predictions
            print(f"  Day {i+1}: ${prediction.predicted_price:.2f} "
                  f"(Range: ${prediction.confidence_interval_lower:.2f} - "
                  f"${prediction.confidence_interval_upper:.2f})")
            
        if len(response.predictions) > 5:
            print(f"  ... and {len(response.predictions) - 5} more days")
        
        # Test model performance comparison
        print("\nModel Performance Comparison:")
        print("-" * 30)
        performances = prediction_handler.get_model_performance("SSI.VN")
        
        for perf in performances:
            print(f"{perf.model_type.upper()} Model:")
            print(f"  MSE: {perf.mse:.4f}")
            print(f"  MAE: {perf.mae:.4f}")
            print(f"  R² Score: {perf.r2_score:.3f}")
        
        return True
        
    except Exception as e:
        print(f"Error during prediction: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_prediction_api()
    
    if success:
        print("\n✅ Prediction API Test Completed Successfully!")
    else:
        print("\n❌ Prediction API Test Failed!")
        
    sys.exit(0 if success else 1)