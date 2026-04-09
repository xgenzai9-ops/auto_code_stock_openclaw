"""
Feature Engineering for Vietnamese Stock Data
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockFeatureEngineer:
    """Engineers features from raw stock data for machine learning models"""
    
    def __init__(self):
        pass
    
    def create_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create technical indicators from stock price data
        
        Args:
            df: DataFrame with stock price data (must have Open, High, Low, Close, Volume columns)
            
        Returns:
            DataFrame with additional technical indicator columns
        """
        if df.empty:
            return df
            
        # Make a copy to avoid modifying the original dataframe
        data = df.copy()
        
        # Moving Averages
        data['MA_5'] = data['Close'].rolling(window=5).mean()
        data['MA_10'] = data['Close'].rolling(window=10).mean()
        data['MA_20'] = data['Close'].rolling(window=20).mean()
        
        # RSI (Relative Strength Index)
        data['RSI'] = self._calculate_rsi(data['Close'])
        
        # Bollinger Bands
        data['BB_Middle'] = data['Close'].rolling(window=20).mean()
        bb_std = data['Close'].rolling(window=20).std()
        data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
        data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
        
        # MACD (Moving Average Convergence Divergence)
        exp1 = data['Close'].ewm(span=12).mean()
        exp2 = data['Close'].ewm(span=26).mean()
        data['MACD'] = exp1 - exp2
        data['MACD_Signal'] = data['MACD'].ewm(span=9).mean()
        
        # Price change percentage
        data['Price_Change_Pct'] = data['Close'].pct_change()
        
        # Volume indicators
        data['Volume_MA'] = data['Volume'].rolling(window=10).mean()
        data['Volume_Ratio'] = data['Volume'] / data['Volume_MA']
        
        # Volatility (standard deviation of returns)
        data['Volatility'] = data['Price_Change_Pct'].rolling(window=10).std()
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index
        
        Args:
            prices: Series of stock prices
            window: RSI window period
            
        Returns:
            Series with RSI values
        """
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def create_lag_features(self, df: pd.DataFrame, lags: List[int] = [1, 2, 3, 5]) -> pd.DataFrame:
        """
        Create lag features for time series prediction
        
        Args:
            df: DataFrame with stock data
            lags: List of lag periods to create
            
        Returns:
            DataFrame with additional lag feature columns
        """
        if df.empty:
            return df
            
        # Make a copy to avoid modifying the original dataframe
        data = df.copy()
        
        # Create lag features for Close price
        for lag in lags:
            data[f'Close_Lag_{lag}'] = data['Close'].shift(lag)
            
        # Create lag differences
        for lag in lags:
            data[f'Close_Diff_{lag}'] = data['Close'] - data[f'Close_Lag_{lag}']
            
        return data
    
    def prepare_data_for_training(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare stock data for machine learning training
        
        Args:
            df: DataFrame with engineered features
            
        Returns:
            Tuple of (features X, target y)
        """
        if df.empty:
            return df, pd.Series()
            
        # Drop rows with NaN values
        data = df.dropna()
        
        if data.empty:
            return data, pd.Series()
            
        # Define feature columns (exclude target and non-feature columns)
        feature_columns = [col for col in data.columns if col not in ['Close', 'Date']]
        
        # Features (X)
        X = data[feature_columns]
        
        # Target (y) - predict next day's closing price
        y = data['Close']
        
        return X, y
    
    def create_sequences(self, data: np.array, seq_length: int) -> Tuple[np.array, np.array]:
        """
        Create sequences for time series prediction models (RNN/LSTM)
        
        Args:
            data: Array of stock data
            seq_length: Length of sequence for each sample
            
        Returns:
            Tuple of (sequences X, targets y)
        """
        X = []
        y = []
        
        for i in range(seq_length, len(data)):
            X.append(data[i-seq_length:i])
            y.append(data[i])
            
        return np.array(X), np.array(y)

def main():
    """Main function to demonstrate usage"""
    # This would typically be used after collecting data
    print("Stock Feature Engineering Module")
    print("This module is designed to work with collected stock data.")
    print("Use the methods to create technical indicators and prepare data for ML models.")

if __name__ == "__main__":
    main()