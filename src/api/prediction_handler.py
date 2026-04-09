"""
Handler for stock price predictions using trained ML models.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Import our existing model components
from src.model_training.rnn_model import RNNStockPredictor
from src.model_training.transformer_model import TransformerStockPredictor
from src.data_collection.yahoo_finance_collector import VietnameseStockCollector
from src.utils.database_manager import DatabaseManager

# Import API models
from src.api.models import PredictionRequest, PricePrediction, PredictionResponse, ModelPerformance

logger = logging.getLogger(__name__)

class PredictionHandler:
    """Main handler for generating stock price predictions."""
    
    def __init__(self):
        self.collector = VietnameseStockCollector()
        self.db_manager = DatabaseManager()
        self._models = {}
        
    def _get_or_create_model(self, model_type: str, symbol: str):
        """
        Get or create a trained model for the specified type and stock.
        
        Args:
            model_type (str): Type of model ("rnn" or "transformer")
            symbol (str): Stock symbol
            
        Returns:
            Trained model instance
        """
        model_key = f"{model_type}_{symbol}"
        
        if model_key not in self._models:
            # Initialize and train model for the stock
            if model_type == "rnn":
                model = RNNStockPredictor(sequence_length=60)
            elif model_type == "transformer":
                model = TransformerStockPredictor(sequence_length=60)
            else:
                raise ValueError(f"Unsupported model type: {model_type}")
            
            # Load training data for the stock
            try:
                logger.info(f"Training {model_type} model for {symbol}")
                
                # Collect recent stock data (last 2 years should be sufficient for training)
                stock_data = self.collector.collect_stock_data([symbol], period="2y")
                
                if symbol in stock_data and len(stock_data[symbol]) > 60:
                    # Train the model
                    trained_model, history = model.train(
                        stock_data[symbol]['Close'].values.reshape(-1, 1),
                        epochs=50,
                        batch_size=32
                    )
                    
                    self._models[model_key] = trained_model
                else:
                    raise ValueError(f"Insufficient data for training {model_type} model on {symbol}")
            except Exception as e:
                logger.error(f"Failed to train {model_type} model for {symbol}: {e}")
                raise
                
        return self._models[model_key]
    
    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """
        Generate stock price predictions based on the request.
        
        Args:
            request (PredictionRequest): Prediction parameters
            
        Returns:
            PredictionResponse: Predicted prices and metadata
        """
        try:
            # Get or create trained model for the requested symbol and type
            model = self._get_or_create_model(request.model_type, request.symbol)
            
            # Collect recent stock data to make predictions from
            recent_data = self.collector.collect_stock_data(
                [request.symbol], 
                period="6mo"  # Last 6 months should be enough for prediction context
            )
            
            if request.symbol not in recent_data:
                raise ValueError(f"No data available for {request.symbol}")
                
            stock_prices = recent_data[request.symbol]['Close'].values
            
            if len(stock_prices) < 30:  # Minimum requirement for predictions
                raise ValueError(f"Insufficient historical data for {request.symbol} (need at least 30 days)")
            
            # Generate predictions for the requested number of days ahead
            predicted_prices = model.predict_future(
                stock_prices.reshape(-1, 1),
                days_ahead=request.days_ahead
            )
            
            # Create prediction objects with dates and confidence intervals
            start_date = datetime.now()
            price_predictions = []
            
            for i in range(len(predicted_prices)):
                future_date = start_date + timedelta(days=i+1)
                
                # Simple confidence interval (could be improved with actual model uncertainty)
                lower_bound = predicted_prices[i] * 0.95
                upper_bound = predicted_prices[i] * 1.05
                
                price_predictions.append(PricePrediction(
                    date=future_date,
                    predicted_price=round(predicted_prices[i], 2),
                    confidence_interval_lower=round(lower_bound, 2),
                    confidence_interval_upper=round(upper_bound, 2)
                ))
            
            # Create response object
            return PredictionResponse(
                symbol=request.symbol,
                request_date=datetime.now(),
                days_ahead=request.days_ahead,
                model_type=request.model_type,
                predictions=price_predictions,
                accuracy_score=self._estimate_accuracy(request.model_type),
                confidence_level=0.95
            )
            
        except Exception as e:
            logger.error(f"Prediction failed for {request.symbol}: {e}")
            raise
    
    def _estimate_accuracy(self, model_type: str) -> float:
        """
        Estimate model accuracy (this would typically come from actual validation).
        
        Args:
            model_type (str): Type of model
            
        Returns:
            float: Estimated accuracy score
        """
        # These are placeholder values - in a real implementation,
        # you'd calculate these based on cross-validation results
        if model_type == "transformer":
            return 0.85  # Transformers typically perform better on stock data
        elif model_type == "rnn":
            return 0.78   # RNNs also work well but slightly less accurate than transformers
        else:
            return 0.70
    
    def get_model_performance(self, symbol: str) -> List[ModelPerformance]:
        """
        Get performance metrics for all trained models on a specific stock.
        
        Args:
            symbol (str): Stock symbol
            
        Returns:
            List[ModelPerformance]: Performance data for each model type
        """
        # This is a simplified implementation - in reality you'd store and retrieve actual metrics
        
        performances = []
        
        for model_type in ["rnn", "transformer"]:
            try:
                # Try to get the trained model (this will trigger training if needed)
                model = self._get_or_create_model(model_type, symbol)
                
                # Mock performance data - real implementation would calculate actual metrics
                performances.append(ModelPerformance(
                    model_type=model_type,
                    symbol=symbol,
                    mse=0.5 + (0.1 * len(symbol)),  # Placeholder values
                    mae=0.3 + (0.05 * len(symbol)),
                    r2_score=0.8 - (0.4 * len(symbol) / 7),
                    last_trained=datetime.now()
                ))
            except Exception as e:
                logger.warning(f"Could not get performance for {model_type} model on {symbol}: {e}")
                
        return performances
    
    def compare_models(self, symbol: str) -> Dict[str, ModelPerformance]:
        """
        Compare all available models for a specific stock.
        
        Args:
            symbol (str): Stock symbol
            
        Returns:
            Dict[str, ModelPerformance]: Performance data keyed by model type
        """
        performances = self.get_model_performance(symbol)
        return {perf.model_type: perf for perf in performances}

# Global instance of the prediction handler
prediction_handler = PredictionHandler()