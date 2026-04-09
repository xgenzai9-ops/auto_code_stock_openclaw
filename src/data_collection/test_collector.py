"""
Test script for Vietnamese stock data collector
"""
import sys
import os

# Add src directory to path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_collection.yahoo_finance_collector import VietnameseStockCollector

def test_data_collection():
    """Test the Vietnamese stock data collection"""
    collector = VietnameseStockCollector()
    
    # Get list of Vietnamese stocks
    symbols = collector.get_vietnamese_stock_list()
    print(f"Found {len(symbols)} Vietnamese stocks")
    print(f"Sample symbols: {symbols[:5]}")
    
    # Test collecting data for a few stocks
    print("\n--- Testing Data Collection ---")
    stock_data = collector.collect_stock_data(symbols[:2], period="5d")
    
    for symbol, data in stock_data.items():
        print(f"\n{symbol}:")
        if not data.empty:
            print(f"  Records: {len(data)}")
            print(f"  Date range: {data.index.min()} to {data.index.max()}")
            print(f"  Price range: {data['Close'].min():.2f} - {data['Close'].max():.2f}")
        else:
            print("  No data available")
    
    # Test collecting stock information
    print("\n--- Testing Stock Information Collection ---")
    stock_info = collector.collect_stock_info(symbols[:2])
    
    for symbol, info in stock_info.items():
        print(f"\n{symbol}:")
        print(f"  Name: {info.get('longName', 'N/A')}")
        print(f"  Sector: {info.get('sector', 'N/A')}")
        if 'previousClose' in info:
            print(f"  Previous Close: {info['previousClose']}")
        if 'fiftyTwoWeekHigh' in info:
            print(f"  52-Week High: {info['fiftyTwoWeekHigh']}")

if __name__ == "__main__":
    test_data_collection()