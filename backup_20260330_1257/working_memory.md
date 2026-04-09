# Current Task

## Goal
Implement machine learning models for Vietnamese stock price prediction

## Current Step
Creating and comparing RNN and Transformer models

## Related Files
- /src/model_training/rnn_model.py
- /src/model_training/transformer_model.py
- /src/model_training/model_comparison.py
- /src/data_pipeline.py
- /src/data_collection/yahoo_finance_collector.py
- /src/data_processing/feature_engineer.py

## Known Issues
- Need to verify correct exchange suffixes for Vietnamese stocks on Yahoo Finance
- Google News scraping may be unreliable due to dynamic content loading
- Stock list is currently hardcoded and needs to be dynamic
- Data storage in database is not yet implemented (mock only)
- Model training requires significant computational resources

## Next Step
- Test model training with sample data
- Implement actual database storage for collected data
- Create model evaluation and selection pipeline
