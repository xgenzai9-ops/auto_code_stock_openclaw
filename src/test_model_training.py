"""
Test script for training RNN and Transformer models with sample data.
"""
import sys
import os
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta

# Add the project root to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_sample_stock_data(symbol: str = "VCB.VN", days: int = 100) -> pd.DataFrame:
    """
    Generate sample stock data for testing
    
    Args:
        symbol: Stock symbol
        days: Number of days of data to generate
        
    Returns:
        DataFrame with sample stock data
    """
    # Generate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Remove weekends (stock markets are closed on weekends)
    dates = dates[dates.weekday < 5]
    
    # Generate realistic stock price data
    np.random.seed(42)  # For reproducible results
    
    # Starting price
    base_price = 100.0
    
    # Create price series with some randomness and trend
    prices = [base_price]
    trends = []
    
    for i in range(len(dates) - 1):
        # Random walk with slight upward trend
        change_percent = np.random.normal(0.0005, 0.02)  # Mean daily change of 0.005%
        new_price = prices[-1] * (1 + change_percent)
        
        # Ensure price doesn't go too low
        new_price = max(new_price, base_price * 0.5)
        
        prices.append(new_price)
        trends.append(change_percent)
    
    # Create OHLC data from the closing prices
    opens = [prices[0]]
    highs = [prices[0] * (1 + abs(np.random.normal(0, 0.01)))]
    lows = [prices[0] * (1 - abs(np.random.normal(0, 0.01)))]
    closes = [prices[0]]
    volumes = [np.random.randint(1000000, 5000000)]  # Random volume
    
    for i in range(1, len(prices)):
        close_price = prices[i]
        
        open_price = closes[-1]  # Previous close as today's open
        high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, 0.01)))
        low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, 0.01)))
        
        opens.append(open_price)
        highs.append(high_price)
        lows.append(low_price)
        closes.append(close_price)
        volumes.append(np.random.randint(1000000, 5000000))
    
    # Create DataFrame
    data = pd.DataFrame({
        'Date': dates[:len(closes)],
        'Open': opens,
        'High': highs,
        'Low': lows,
        'Close': closes,
        'Volume': volumes
    })
    
    logger.info(f"Generated sample data for {symbol} with {len(data)} days")
    return data

def test_model_training():
    """
    Test training both RNN and Transformer models with sample data.
    """
    logger.info("Starting model training tests...")
    
    # Generate sample stock data
    sample_data = generate_sample_stock_data()
    print(f"Sample data shape: {sample_data.shape}")
    print(sample_data.head())
    
    try:
        # Test RNN Model
        from src.model_training.rnn_model import RNNStockPredictor
        
        logger.info("Testing RNN model...")
        rnn_model = RNNStockPredictor(sequence_length=30)
        
        # Prepare data
        X_train, y_train, X_test, y_test = rnn_model.prepare_data(sample_data)
        print(f"RNN - Training set shape: {X_train.shape}, Test set shape: {X_test.shape}")
        
        # Train model (using fewer epochs for testing)
        history = rnn_model.train(X_train, y_train, X_test, y_test, epochs=5, batch_size=32)
        print("RNN Model training completed")
        
        # Make predictions
        if len(X_test) > 0:
            predictions = rnn_model.predict(X_test[:5])  # Predict on first 5 samples
            print(f"Sample RNN predictions: {predictions.flatten()}")
            
    except Exception as e:
        logger.error(f"Error testing RNN model: {str(e)}")
    
    try:
        # Test Transformer Model
        from src.model_training.transformer_model import TransformerStockPredictor
        
        logger.info("Testing Transformer model...")
        transformer_model = TransformerStockPredictor(sequence_length=30)
        
        # Prepare data (same as for RNN)
        X_train, y_train, X_test, y_test = transformer_model.prepare_data(sample_data)
        print(f"Transformer - Training set shape: {X_train.shape}, Test set shape: {X_test.shape}")
        
        # Train model (using fewer epochs for testing)
        history = transformer_model.train(X_train, y_train, X_test, y_test, epochs=5, batch_size=32)
        print("Transformer Model training completed")
        
        # Make predictions
        if len(X_test) > 0:
            predictions = transformer_model.predict(X_test[:5])  # Predict on first 5 samples
            print(f"Sample Transformer predictions: {predictions.flatten()}")
            
    except Exception as e:
        logger.error(f"Error testing Transformer model: {str(e)}")
    
    try:
        # Test Model Comparison Framework
        from src.model_training.model_comparison import ModelComparator
        
        logger.info("Testing Model Comparator...")
        
        # Create comparator and add models
        comparator = ModelComparator()
        
        # Add both models to the comparator
        rnn_model_full = RNNStockPredictor(sequence_length=30)
        transformer_model_full = TransformerStockPredictor(sequence_length=30)
        
        comparator.add_model('RNN', rnn_model_full)
        comparator.add_model('Transformer', transformer_model_full)
        
        # Train both models with sample data
        print("Training both models for comparison...")
        comparator.train_models(sample_data, epochs=5, batch_size=32)
        
        # Evaluate and compare models
        evaluation_results = comparator.evaluate_models()
        
        # Display results
        print("\nModel Evaluation Results:")
        print("=" * 40)
        for model_name, metrics in evaluation_results.items():
            print(f"{model_name}:")
            print(f"  MSE: {metrics['MSE']:.6f}")
            print(f"  MAE: {metrics['MAE']:.6f}")
            print(f"  RMSE: {metrics['RMSE']:.6f}")
        
        # Get the best model
        try:
            best_model_name, best_model, best_score = comparator.get_best_model()
            print(f"\nBest Model: {best_model_name} with RMSE: {best_score:.4f}")
        except Exception as e:
            logger.error(f"Error getting best model: {str(e)}")
            
    except ImportError as e:
        logger.warning(f"Could not import some modules for comparison testing: {str(e)}")
    except Exception as e:
        logger.error(f"Error in model comparison test: {str(e)}")

def main():
    """Main function to run tests"""
    print("Vietnamese Stock Analysis - Model Training Test")
    print("=" * 50)
    
    # Run the model training tests
    test_model_training()
    
    print("\nTest completed!")

if __name__ == "__main__":
    main()