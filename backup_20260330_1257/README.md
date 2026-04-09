# Vietnamese Stock Analysis with AI

An AI-powered system for analyzing and predicting Vietnamese stock prices using machine learning models.

## Project Overview

This project aims to:
1. Collect Vietnamese stock data from Yahoo Finance
2. Gather relevant news from Google News
3. Process and analyze the data
4. Train Transformer and RNN models for price prediction
5. Provide an API for accessing predictions

## Directory Structure

```
src/
├── config/          # Configuration files
├── data_collection/ # Data collection components
├── data_processing/ # Data cleaning and feature engineering
├── model_training/  # Machine learning model implementation
├── api/            # REST API endpoints
└── utils/          # Utility functions
```

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Data Collection

```python
# Collect Vietnamese stock data
from src.data_collection.yahoo_finance_colollector import VietnameseStockCollector

collector = VietnameseStockCollector()
symbols = collector.get_vietnamese_stock_list()
stock_data = collector.collect_stock_data(symbols[:5], period="1y")

# Collect news sentiment data
from src.data_collection.google_news_collector import GoogleNewsCollector

news_collector = GoogleNewsCollector()
articles = news_collector.search_vietnamese_stock_news(
    query="thị trường chứng khoán Việt Nam", 
    time_period="w"
)
```

### Running the Data Pipeline

```python
# Run the complete data pipeline
from src.data_pipeline import DataPipeline

pipeline = DataPipeline()
results = pipeline.run_full_pipeline(symbols=['VCB.VN', 'FPT.VN'], period="1mo")
```

### Training Machine Learning Models

```python
# Train and compare RNN and Transformer models
from src.model_training.rnn_model import RNNStockPredictor
from src.model_training.transformer_model import TransformerStockPredictor
from src.model_training.model_comparison import ModelComparator

# Initialize models
rnn_model = RNNStockPredictor(sequence_length=60)
transformer_model = TransformerStockPredictor(sequence_length=60)

# Create comparator and add models
comparator = ModelComparator()
comparator.add_model('RNN', rnn_model)
comparator.add_model('Transformer', transformer_model)

# Train models (using sample data)
# comparator.train_models(sample_data, epochs=10)

# Compare models
# best_model_name, best_model, best_score = comparator.get_best_model()
```

## Features

- [x] Vietnamese stock data collection from Yahoo Finance
- [x] Google News sentiment analysis
- [x] Feature engineering with technical indicators
- [x] Data pipeline integration
- [x] Database storage implementation
- [x] Transformer model implementation
- [x] RNN model implementation
- [x] Model comparison framework
- [ ] Model training pipeline (in progress)
- [ ] REST API for predictions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License.