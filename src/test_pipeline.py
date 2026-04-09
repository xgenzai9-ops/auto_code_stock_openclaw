"""
Test script for the Vietnamese Stock Analysis Data Pipeline
"""
import sys
import os

# Add src directory to path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from src.data_pipeline import DataPipeline

def test_data_pipeline():
    """Test the data pipeline with a few sample stocks"""
    print("Testing Vietnamese Stock Analysis Data Pipeline")
    print("=" * 50)
    
    try:
        # Initialize the pipeline
        pipeline = DataPipeline()
        
        # Test with a couple of well-known Vietnamese stocks
        symbols = ['VCB.VN', 'FPT.VN']  # Vietcombank and FPT Corporation
        
        print(f"Running pipeline for {len(symbols)} sample stocks: {symbols}")
        
        # Run the pipeline
        results = pipeline.run_full_pipeline(symbols=symbols, period="5d")
        
        # Display results
        print("\nPipeline Results:")
        print(f"- Stock data collected: {len(results['stock_data'])}")
        print(f"- News articles collected: {len(results['news_data'])}")
        print(f"- Engineered datasets: {len(results['engineered_data'])}")
        
        # Show some sample data
        for symbol, df in results['stock_data'].items():
            print(f"\n{symbol} - Raw Data:")
            if not df.empty:
                print(df.head(2))
            
        for symbol, df in results['engineered_data'].items():
            print(f"\n{symbol} - Engineered Data (columns):")
            if not df.empty:
                print(list(df.columns)[:10])  # Show first 10 column names
                print(f"Total columns: {len(df.columns)}")
        
        print("\nPipeline test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error testing pipeline: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_components():
    """Test individual components"""
    print("\nTesting Individual Components")
    print("=" * 30)
    
    try:
        from src.data_collection.yahoo_finance_collector import VietnameseStockCollector
        from src.data_collection.google_news_collector import GoogleNewsCollector
        from src.data_processing.feature_engineer import StockFeatureEngineer
        
        # Test stock collector
        print("1. Testing VietnameseStockCollector...")
        collector = VietnameseStockCollector()
        symbols = collector.get_vietnamese_stock_list()
        print(f"   Found {len(symbols)} Vietnamese stocks")
        
        # Test feature engineer
        print("2. Testing StockFeatureEngineer...")
        engineer = StockFeatureEngineer()
        print("   Feature engineering module loaded successfully")
        
        # Test news collector
        print("3. Testing GoogleNewsCollector...")
        news_collector = GoogleNewsCollector()
        print("   News collection module loaded successfully")
        
        print("\nAll components loaded successfully!")
        return True
        
    except Exception as e:
        print(f"Error testing components: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Test individual components first
    if test_components():
        # Then test the full pipeline
        test_data_pipeline()