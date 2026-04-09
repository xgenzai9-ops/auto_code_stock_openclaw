"""
Data Pipeline for Vietnamese Stock Analysis Project

This module orchestrates the entire data collection, processing, and storage workflow.
"""
import pandas as pd
import logging
from typing import List, Dict
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataPipeline:
    """Orchestrates the data collection, processing, and storage pipeline"""
    
    def __init__(self):
        self.setup_components()
    
    def setup_components(self):
        """Initialize all required components"""
        try:
            from src.data_collection.yahoo_finance_collector import VietnameseStockCollector
            from src.data_collection.google_news_collector import GoogleNewsCollector
            from src.data_processing.feature_engineer import StockFeatureEngineer
            from src.config.database import get_db_manager
            
            self.stock_collector = VietnameseStockCollector()
            self.news_collector = GoogleNewsCollector()
            self.feature_engineer = StockFeatureEngineer()
            self.db_manager = get_db_manager()
            
            logger.info("All components initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing components: {str(e)}")
            raise
    
    def run_full_pipeline(self, symbols: List[str] = None, period: str = "1mo"):
        """
        Run the complete data pipeline
        
        Args:
            symbols: List of stock symbols to process (if None, use default list)
            period: Time period for stock data collection
        """
        logger.info("Starting full data pipeline run")
        
        # Step 1: Collect stock data
        stock_data = self.collect_stock_data(symbols, period)
        
        # Step 2: Engineer features
        engineered_data = self.engineer_features(stock_data)
        
        # Step 3: Collect news sentiment
        news_data = self.collect_news_sentiment()
        
        # Step 4: Store data in database
        stored_data = self.store_data(engineered_data, news_data)
        
        logger.info("Full data pipeline run completed")
        return {
            'stock_data': stock_data,
            'engineered_data': engineered_data,
            'news_data': news_data,
            'stored_data': stored_data
        }
    
    def collect_stock_data(self, symbols: List[str] = None, period: str = "1mo") -> Dict[str, pd.DataFrame]:
        """
        Collect stock data for specified symbols
        
        Args:
            symbols: List of stock symbols to process
            period: Time period for stock data collection
            
        Returns:
            Dictionary mapping symbols to their dataframes
        """
        logger.info("Collecting stock data")
        
        if symbols is None:
            symbols = self.stock_collector.get_vietnamese_stock_list()
            logger.info(f"Using default list of {len(symbols)} Vietnamese stocks")
        
        # Collect stock data
        stock_data = self.stock_collector.collect_stock_data(symbols, period)
        
        logger.info(f"Collected data for {len(stock_data)} stocks")
        return stock_data
    
    def engineer_features(self, stock_data: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Engineer features for all collected stock data
        
        Args:
            stock_data: Dictionary mapping symbols to their raw dataframes
            
        Returns:
            Dictionary mapping symbols to their engineered dataframes
        """
        logger.info("Engineering features for stock data")
        
        engineered_data = {}
        
        for symbol, df in stock_data.items():
            try:
                # Create technical indicators
                df_with_indicators = self.feature_engineer.create_technical_indicators(df)
                
                # Create lag features
                df_with_features = self.feature_engineer.create_lag_features(df_with_indicators)
                
                engineered_data[symbol] = df_with_features
                
            except Exception as e:
                logger.error(f"Error engineering features for {symbol}: {str(e)}")
                # Store the original data if feature engineering fails
                engineered_data[symbol] = df
        
        logger.info(f"Engineered features for {len(engineered_data)} stocks")
        return engineered_data
    
    def collect_news_sentiment(self, query: str = "thị trường chứng khoán Việt Nam") -> List[Dict]:
        """
        Collect news sentiment data
        
        Args:
            query: Search query for news collection
            
        Returns:
            List of news articles
        """
        logger.info("Collecting news sentiment data")
        
        # Collect news articles
        articles = self.news_collector.search_vietnamese_stock_news(query, time_period="w")
        
        logger.info(f"Collected {len(articles)} news articles")
        return articles
    
    def store_data(self, engineered_data: Dict[str, pd.DataFrame], 
                   news_data: List[Dict]) -> Dict:
        """
        Store collected and processed data in the database
        
        Args:
            engineered_data: Dictionary of engineered stock data
            news_data: List of news articles
            
        Returns:
            Storage operation results
        """
        logger.info("Storing data in database")
        
        try:
            # Initialize database tables if they don't exist
            from src.config.database import initialize_database
            initialize_database()
            
            stored_results = {
                'stock_count': 0,
                'news_count': 0,
                'technical_indicators_count': 0,
                'timestamp': datetime.now().isoformat()
            }
            
            # Store stock data and technical indicators
            for symbol, df in engineered_data.items():
                if not df.empty:
                    try:
                        # Insert stock information (if it doesn't exist)
                        insert_stock_query = """
                            INSERT INTO stocks (symbol, name) 
                            VALUES (%s, %s) 
                            ON CONFLICT (symbol) DO NOTHING
                        """ if "postgresql" in self.db_manager.connection_string.lower() else """
                            INSERT OR IGNORE INTO stocks (symbol, name) 
                            VALUES (?, ?)
                        """
                        
                        # For simplicity, we'll use the symbol as both symbol and name
                        self.db_manager.execute_command(insert_stock_query, (symbol, symbol))
                        
                        # Get stock ID
                        get_stock_id_query = "SELECT id FROM stocks WHERE symbol = %s" if "postgresql" in self.db_manager.connection_string.lower() else "SELECT id FROM stocks WHERE symbol = ?"
                        stock_result = self.db_manager.execute_query(get_stock_id_query, (symbol,))
                        stock_id = stock_result[0]['id'] if stock_result else None
                        
                        if stock_id:
                            # Prepare stock price data
                            price_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
                            
                            # Filter dataframe to only include these columns that exist in the DataFrame
                            available_price_columns = [col for col in price_columns if col in df.columns]
                            if available_price_columns:
                                prices_df = df[available_price_columns].copy()
                                
                                # Add stock_id column
                                prices_df['stock_id'] = stock_id
                                
                                # Rename columns to match database schema
                                column_mapping = {
                                    'Date': 'date',
                                    'Open': 'open_price',
                                    'High': 'high_price',
                                    'Low': 'low_price',
                                    'Close': 'close_price',
                                    'Volume': 'volume'
                                }
                                
                                # Only rename columns that exist in the dataframe
                                existing_mapping = {k: v for k, v in column_mapping.items() if k in prices_df.columns}
                                prices_df.rename(columns=existing_mapping, inplace=True)
                                
                                # Insert stock prices data
                                inserted_prices = self.db_manager.insert_dataframe(prices_df, 'stock_prices')
                                stored_results['stock_count'] += inserted_prices
                            
                            # Prepare technical indicators data
                            indicator_columns = [
                                'Date', 'MA_5', 'MA_10', 'MA_20', 'RSI', 
                                'BB_Upper', 'BB_Middle', 'BB_Lower', 
                                'MACD', 'MACD_Signal', 'Price_Change_Pct',
                                'Volume_Ratio', 'Volatility'
                            ]
                            
                            # Filter dataframe to only include these columns that exist in the DataFrame
                            available_indicator_columns = [col for col in indicator_columns if col in df.columns]
                            if available_indicator_columns:
                                indicators_df = df[available_indicator_columns].copy()
                                
                                # Add stock_id column
                                indicators_df['stock_id'] = stock_id
                                
                                # Rename columns to match database schema
                                indicator_mapping = {
                                    'Date': 'date',
                                    'MA_5': 'ma_5',
                                    'MA_10': 'ma_10',
                                    'MA_20': 'ma_20',
                                    'RSI': 'rsi',
                                    'BB_Upper': 'bb_upper',
                                    'BB_Middle': 'bb_middle',
                                    'BB_Lower': 'bb_lower',
                                    'MACD': 'macd',
                                    'MACD_Signal': 'macd_signal',
                                    'Price_Change_Pct': 'price_change_pct',
                                    'Volume_Ratio': 'volume_ratio',
                                    'Volatility': 'volatility'
                                }
                                
                                # Only rename columns that exist in the dataframe
                                existing_indicator_mapping = {k: v for k, v in indicator_mapping.items() if k in indicators_df.columns}
                                indicators_df.rename(columns=existing_indicator_mapping, inplace=True)
                                
                                # Insert technical indicators data
                                inserted_indicators = self.db_manager.insert_dataframe(indicators_df, 'technical_indicators')
                                stored_results['technical_indicators_count'] += inserted_indicators
                    
                    except Exception as e:
                        logger.error(f"Error storing data for {symbol}: {str(e)}")
            
            # Store news articles
            if news_data:
                try:
                    # Convert list of dictionaries to DataFrame
                    news_df = pd.DataFrame(news_data)
                    
                    # Insert news articles
                    inserted_news = self.db_manager.insert_dataframe(news_df, 'news_articles')
                    stored_results['news_count'] = inserted_news
                    
                except Exception as e:
                    logger.error(f"Error storing news data: {str(e)}")
            
            logger.info("Data storage completed successfully")
            return stored_results
            
        except Exception as e:
            logger.error(f"Error in store_data: {str(e)}")
            # Return partial results if available
            return {
                'stock_count': 0,
                'news_count': 0,
                'technical_indicators_count': 0,
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }

def main():
    """Main function to demonstrate usage"""
    print("Vietnamese Stock Analysis Data Pipeline")
    print("=" * 50)
    
    try:
        # Initialize the pipeline
        pipeline = DataPipeline()
        
        # Run a sample pipeline for a few stocks
        symbols = ['VCB.VN', 'FPT.VN']  # Example Vietnamese stock symbols
        results = pipeline.run_full_pipeline(symbols=symbols, period="5d")
        
        print(f"Pipeline completed successfully:")
        print(f"- Stock data collected: {len(results['stock_data'])}")
        print(f"- News articles collected: {len(results['news_data'])}")
        print(f"- Engineered datasets: {len(results['engineered_data'])}")
        if 'stored_data' in results:
            stored = results['stored_data']
            print(f"- Stock prices stored: {stored.get('stock_count', 0)}")
            print(f"- Technical indicators stored: {stored.get('technical_indicators_count', 0)}")
            print(f"- News articles stored: {stored.get('news_count', 0)}")
        
    except Exception as e:
        logger.error(f"Error running pipeline: {str(e)}")
        print(f"Pipeline failed with error: {str(e)}")

if __name__ == "__main__":
    main()