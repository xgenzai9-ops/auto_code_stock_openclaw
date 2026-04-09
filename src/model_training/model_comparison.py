"""
Model Comparison for Vietnamese Stock Price Prediction

This module trains and compares RNN and Transformer models for stock price prediction.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelComparator:
    """Compares different ML models for stock price prediction"""
    
    def __init__(self):
        self.models = {}
        self.results = {}
        
    def add_model(self, name: str, model_instance):
        """
        Add a model to the comparator
        
        Args:
            name: Name of the model
            model_instance: Model instance with train and predict methods
        """
        self.models[name] = model_instance
        logger.info(f"Added model: {name}")
    
    def train_models(self, data: pd.DataFrame, target_column: str = 'Close', **kwargs):
        """
        Train all added models
        
        Args:
            data: DataFrame with stock price data
            target_column: Column to predict
            **kwargs: Additional arguments for model training
        """
        logger.info("Training all models...")
        
        for name, model in self.models.items():
            try:
                logger.info(f"Training {name} model...")
                
                # Prepare data
                X_train, y_train, X_test, y_test = model.prepare_data(data, target_column)
                
                # Train model
                history = model.train(X_train, y_train, X_test, y_test, **kwargs)
                
                # Store results
                self.results[name] = {
                    'history': history,
                    'X_test': X_test,
                    'y_test': y_test,
                    'model': model
                }
                
                logger.info(f"{name} model training completed")
                
            except Exception as e:
                logger.error(f"Error training {name} model: {str(e)}")
    
    def evaluate_models(self):
        """
        Evaluate all trained models
        
        Returns:
            Dictionary with evaluation results for each model
        """
        if not self.results:
            raise ValueError("No models have been trained yet.")
        
        evaluation_results = {}
        
        for name, result in self.results.items():
            try:
                logger.info(f"Evaluating {name} model...")
                
                # Make predictions
                X_test = result['X_test']
                y_test = result['y_test']
                model = result['model']
                
                predictions = model.predict(X_test)
                
                # Calculate metrics
                mse = mean_squared_error(y_test, predictions)
                mae = mean_absolute_error(y_test, predictions)
                rmse = np.sqrt(mse)
                
                evaluation_results[name] = {
                    'MSE': mse,
                    'MAE': mae,
                    'RMSE': rmse,
                    'predictions': predictions
                }
                
                logger.info(f"{name} - MSE: {mse:.4f}, MAE: {mae:.4f}, RMSE: {rmse:.4f}")
                
            except Exception as e:
                logger.error(f"Error evaluating {name} model: {str(e)}")
        
        return evaluation_results
    
    def get_best_model(self, metric: str = 'RMSE'):
        """
        Get the best performing model based on a specified metric
        
        Args:
            metric: Metric to use for comparison (MSE, MAE, RMSE)
            
        Returns:
            Tuple of (best_model_name, best_model_instance, best_score)
        """
        if not self.results:
            raise ValueError("No models have been trained yet.")
        
        evaluation_results = self.evaluate_models()
        
        # Find the best model based on the specified metric
        best_model_name = None
        best_score = float('inf')
        
        for name, results in evaluation_results.items():
            score = results[metric]
            if score < best_score:
                best_score = score
                best_model_name = name
        
        best_model = self.results[best_model_name]['model']
        
        logger.info(f"Best model: {best_model_name} with {metric}: {best_score:.4f}")
        
        return best_model_name, best_model, best_score

def main():
    """Main function for testing"""
    print("Model Comparator Module")
    print("This module compares different ML models for stock price prediction.")
    print("Use the methods to train, evaluate, and compare models.")

if __name__ == "__main__":
    main()