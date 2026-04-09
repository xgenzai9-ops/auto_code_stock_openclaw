"""
Vietnamese Stock Data Collector from Yahoo Finance
"""
import yfinance as yf
import pandas as pd
from typing import List, Dict, Optional
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VietnameseStockCollector:
    """Collects Vietnamese stock data from Yahoo Finance"""
    
    def __init__(self):
        # Common Vietnamese stock exchanges and their suffixes for Yahoo Finance
        self.exchange_suffixes = {
            'HOSE': '.VN',   # Ho Chi Minh Stock Exchange
            'HNX': '.HN',    # Hanoi Stock Exchange
            'UPCOM': '.UP'   # Unlisted Public Company Market (corrected)
        }
        
    def get_vietnamese_stock_list(self) -> List[str]:
        """
        Get list of Vietnamese stocks available on Yahoo Finance.
        This is a sample - in practice, you would need to maintain or fetch
        an updated list of Vietnamese stock symbols.
        """
        # Sample Vietnamese stocks (you'll want to expand this)
        vietnamese_stocks = [
            'VCB',    # Vietcombank
            'VNM',    # Vinamilk
            'MSN',    # Masan Group
            'FPT',    # FPT Corporation
            'MWG',    # Mobile World Investment
            'VIC',    # Vingroup
            'VHM',    # Vinhomes
            'PLX',    # Petrolimex
            'STB',    # Sacombank
            'TPB'     # TPBank
        ]
        
        return vietnamese_stocks
    
    def add_exchange_suffix(self, symbol: str) -> List[str]:
        """
        Add exchange suffixes to a stock symbol and return all possible combinations
        
        Args:
            symbol: Stock symbol without exchange suffix
            
        Returns:
            List of possible symbols with different exchange suffixes
        """
        # Try HOSE first (most common)
        return [f"{symbol}{suffix}" for suffix in self.exchange_suffixes.values()]
    
    def collect_stock_data(self, symbols: List[str], period: str = "1y") -> Dict[str, pd.DataFrame]:
        """
        Collect stock data for given symbols
        
        Args:
            symbols: List of stock symbols (without exchange suffix)
            period: Time period to fetch (e.g., '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
            
        Returns:
            Dictionary mapping stock symbols to their dataframes
        """
        stock_data = {}
        
        for symbol in symbols:
            # Try different exchange suffixes
            possible_symbols = self.add_exchange_suffix(symbol)
            
            data_found = False
            for full_symbol in possible_symbols:
                try:
                    logger.info(f"Fetching data for {full_symbol}")
                    ticker = yf.Ticker(full_symbol)
                    
                    # Get historical market data
                    hist = ticker.history(period=period)
                    
                    if not hist.empty:
                        stock_data[symbol] = hist  # Store with original symbol as key
                        logger.info(f"Successfully collected data for {symbol} ({len(hist)} records)")
                        data_found = True
                        break  # Stop trying other suffixes once we find data
                        
                except Exception as e:
                    continue  # Try next suffix
                    
            if not data_found:
                logger.warning(f"No data found for {symbol}")
                
        return stock_data
    
    def collect_stock_info(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        Collect basic information about stocks
        
        Args:
            symbols: List of stock symbols (without exchange suffix)
            
        Returns:
            Dictionary mapping stock symbols to their info
        """
        stock_info = {}
        
        for symbol in symbols:
            # Try different exchange suffixes
            possible_symbols = self.add_exchange_suffix(symbol)
            
            info_found = False
            for full_symbol in possible_symbols:
                try:
                    logger.info(f"Fetching info for {full_symbol}")
                    ticker = yf.Ticker(full_symbol)
                    
                    # Get stock information
                    info = ticker.info
                    
                    if info:
                        stock_info[symbol] = info  # Store with original symbol as key
                        logger.info(f"Successfully collected info for {symbol}")
                        info_found = True
                        break  # Stop trying other suffixes once we find data
                        
                except Exception as e:
                    continue  # Try next suffix
                    
            if not info_found:
                logger.warning(f"No info found for {symbol}")
                
        return stock_info

def main():
    """Main function to demonstrate usage"""
    collector = VietnameseStockCollector()
    
    # Get list of Vietnamese stocks
    symbols = collector.get_vietnamese_stock_list()
    print(f"Found {len(symbols)} Vietnamese stocks: {symbols[:5]}...")
    
    # Collect recent data (last 1 month)
    stock_data = collector.collect_stock_data(symbols[:3], period="1mo")
    
    # Display results
    for symbol, data in stock_data.items():
        print(f"\n{symbol}:")
        if not data.empty:
            print(data.tail())
        
    # Collect stock information
    stock_info = collector.collect_stock_info(symbols[:5])
    
    # Display some info
    for symbol, info in stock_info.items():
        print(f"\n{symbol} Info:")
        print(f"  Name: {info.get('longName', 'N/A')}")
        print(f"  Sector: {info.get('sector', 'N/A')}")
        print(f"  Industry: {info.get('industry', 'N/A')}")

if __name__ == "__main__":
    main()