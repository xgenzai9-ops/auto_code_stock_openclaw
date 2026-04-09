"""
Test script for all data collectors (stock data + news)
"""
import sys
import os

# Add src directory to path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_collection.yahoo_finance_collector import VietnameseStockCollector
from src.data_collection.google_news_collector import GoogleNewsCollector

def test_all_collectors():
    """Test all data collectors together"""
    print("=== Testing Vietnamese Stock Data Collection ===")
    
    # Test stock data collection
    stock_collector = VietnameseStockCollector()
    symbols = stock_collector.get_vietnamese_stock_list()
    print(f"Found {len(symbols)} Vietnamese stocks")
    
    # Collect data for a few stocks
    stock_data = stock_collector.collect_stock_data(symbols[:2], period="5d")
    
    for symbol, data in stock_data.items():
        print(f"\n{symbol}:")
        if not data.empty:
            print(f"  Records: {len(data)}")
            print(f"  Date range: {data.index.min()} to {data.index.max()}")
            print(f"  Price range: {data['Close'].min():.2f} - {data['Close'].max():.2f}")
        else:
            print("  No data available")
    
    print("\n=== Testing Google News Collection ===")
    
    # Test news collection
    news_collector = GoogleNewsCollector()
    
    # Search for Vietnamese stock market news from the past week
    print("Searching for Vietnamese stock market news...")
    articles = news_collector.search_vietnamese_stock_news(
        query="thị trường chứng khoán Việt Nam", 
        time_period="w"
    )
    
    print(f"Found {len(articles)} articles")
    
    # Display some results
    for i, article in enumerate(articles[:3]):
        print(f"\n{i+1}. {article['title']}")
        if article['link']:
            print(f"   Link: {article['link']}")
        if article['source_time_text']:
            print(f"   Time: {article['source_time_text']}")

if __name__ == "__main__":
    test_all_collectors()