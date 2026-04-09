"""
Data models for the prediction API.
"""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class PredictionRequest:
    """Model for prediction request parameters."""
    symbol: str
    days_ahead: int = 30
    model_type: str = "transformer"  # or "rnn"
    
@dataclass
class PricePrediction:
    """Model for individual price predictions."""
    date: datetime
    predicted_price: float
    confidence_interval_lower: float
    confidence_interval_upper: float
    
@dataclass
class PredictionResponse:
    """Model for prediction API response."""
    symbol: str
    request_date: datetime
    days_ahead: int
    model_type: str
    predictions: List[PricePrediction]
    accuracy_score: Optional[float] = None
    confidence_level: float = 0.95
    
@dataclass
class ModelPerformance:
    """Model for storing model performance metrics."""
    model_type: str
    symbol: str
    mse: float
    mae: float
    r2_score: float
    last_trained: datetime