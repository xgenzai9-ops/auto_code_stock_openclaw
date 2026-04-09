"""
Transformer Model for Vietnamese Stock Price Prediction
"""
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.preprocessing import MinMaxScaler
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TimeSeriesTransformer(keras.Model):
    """Transformer model for time series prediction"""
    
    def __init__(self, num_heads, dff, input_dim, output_dim, dropout_rate=0.1):
        super(TimeSeriesTransformer, self).__init__()
        
        self.encoder_layer = layers.MultiHeadAttention(
            num_heads=num_heads, key_dim=input_dim, dropout=dropout_rate
        )
        self.ffn = keras.Sequential([
            layers.Dense(dff, activation='relu'),
            layers.Dense(input_dim)
        ])
        self.layernorm1 = layers.LayerNormalization(epsilon=1e-6)
        self.layernorm2 = layers.LayerNormalization(epsilon=1e-6)
        self.dropout1 = layers.Dropout(dropout_rate)
        self.dropout2 = layers.Dropout(dropout_rate)
        self.output_layer = layers.Dense(output_dim)

    def call(self, inputs, training=None):
        """Forward pass"""
        attn_output = self.encoder_layer(inputs, inputs)
        attn_output = self.dropout1(attn_output, training=training)
        out1 = self.layernorm1(inputs + attn_output)
        
        ffn_output = self.ffn(out1)
        ffn_output = self.dropout2(ffn_output, training=training)
        out2 = self.layernorm2(out1 + ffn_output)
        
        # Apply output layer to the last time step
        output = self.output_layer(out2[:, -1, :])
        return output

class TransformerStockPredictor:
    """Transformer model for stock price prediction"""
    
    def __init__(self, sequence_length: int = 60, num_heads: int = 4, dff: int = 128):
        self.sequence_length = sequence_length
        self.num_heads = num_heads
        self.dff = dff
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        
    def prepare_data(self, data: pd.DataFrame, target_column: str = 'Close') -> tuple:
        """
        Prepare data for Transformer training
        
        Args:
            data: DataFrame with stock price data
            target_column: Column to predict
            
        Returns:
            Tuple of (X_train, y_train, X_test, y_test)
        """
        # Use only the target column for prediction
        prices = data[target_column].values.reshape(-1, 1)
        
        # Scale the data
        scaled_data = self.scaler.fit_transform(prices)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i, 0])
            y.append(scaled_data[i, 0])
            
        X, y = np.array(X), np.array(y)
        
        # Split into train and test sets (80/20 split)
        split_idx = int(len(X) * 0.8)
        
        X_train = X[:split_idx]
        X_test = X[split_idx:]
        y_train = y[:split_idx]
        y_test = y[split_idx:]
        
        # Reshape for Transformer input (samples, time steps, features)
        X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
        X_test = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1))
        
        return X_train, y_train, X_test, y_test
    
    def build_model(self, input_shape: tuple):
        """
        Build the Transformer model
        
        Args:
            input_shape: Shape of input data (time_steps, features)
        """
        # Create the transformer model
        inputs = keras.Input(shape=input_shape)
        transformer = TimeSeriesTransformer(
            num_heads=self.num_heads,
            dff=self.dff,
            input_dim=input_shape[-1],
            output_dim=1
        )
        
        outputs = transformer(inputs)
        model = keras.Model(inputs, outputs)
        
        model.compile(
            optimizer='adam',
            loss='mean_squared_error',
            metrics=['mae']
        )
        
        self.model = model
        logger.info("Transformer model built successfully")
        return model
    
    def train(self, X_train, y_train, X_test, y_test, epochs: int = 50, batch_size: int = 32):
        """
        Train the Transformer model
        
        Args:
            X_train: Training features
            y_train: Training targets
            X_test: Test features
            y_test: Test targets
            epochs: Number of training epochs
            batch_size: Batch size for training
            
        Returns:
            Training history
        """
        if self.model is None:
            self.build_model((X_train.shape[1], 1))
        
        # Add early stopping
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss', 
            patience=10, 
            restore_best_weights=True
        )
        
        # Train the model
        history = self.model.fit(
            X_train, y_train,
            batch_size=batch_size,
            epochs=epochs,
            validation_data=(X_test, y_test),
            callbacks=[early_stopping],
            verbose=1
        )
        
        logger.info("Transformer model training completed")
        return history
    
    def predict(self, X):
        """
        Make predictions using the trained model
        
        Args:
            X: Input data for prediction
            
        Returns:
            Predicted values
        """
        if self.model is None:
            raise ValueError("Model not trained yet. Call train() first.")
        
        predictions = self.model.predict(X)
        
        # Inverse transform to get actual prices
        predictions = self.scaler.inverse_transform(predictions)
        
        return predictions
    
    def save_model(self, filepath: str):
        """
        Save the trained model
        
        Args:
            filepath: Path to save the model
        """
        if self.model is None:
            raise ValueError("No model to save. Train the model first.")
            
        self.model.save(filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load a trained model
        
        Args:
            filepath: Path to load the model from
        """
        self.model = keras.models.load_model(filepath)
        logger.info(f"Model loaded from {filepath}")

def main():
    """Main function for testing"""
    print("Transformer Stock Predictor Module")
    print("This module implements a Transformer model for stock price prediction.")
    print("Use the methods to train and predict stock prices.")

if __name__ == "__main__":
    main()