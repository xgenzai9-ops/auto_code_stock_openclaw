"""
Database Connection and Operations for Vietnamese Stock Analysis Project
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
import logging
from typing import List, Dict, Optional, Any
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections
        
        Yields:
            Database connection object
        """
        conn = None
        try:
            # For development/testing purposes, we'll use SQLite if PostgreSQL is not available
            if "postgresql" in self.connection_string.lower():
                import psycopg2
                conn = psycopg2.connect(self.connection_string)
            else:
                # Fallback to SQLite for local testing
                import sqlite3
                conn = sqlite3.connect('stock_data.db')
                
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict]:
        """
        Execute a SELECT query and return results
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result rows as dictionaries
        """
        with self.get_connection() as conn:
            if "postgresql" in self.connection_string.lower():
                cursor = conn.cursor(cursor_factory=RealDictCursor)
            else:
                # SQLite fallback
                import sqlite3
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
            cursor.execute(query, params)
            
            if "postgresql" in self.connection_string.lower():
                results = cursor.fetchall()
                return [dict(row) for row in results]
            else:
                # SQLite implementation
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def execute_command(self, command: str, params: Optional[tuple] = None) -> int:
        """
        Execute an INSERT/UPDATE/DELETE command
        
        Args:
            command: SQL command string
            params: Command parameters
            
        Returns:
            Number of affected rows
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Handle SQLite syntax differences for CREATE TABLE IF NOT EXISTS
            if "postgresql" not in self.connection_string.lower():
                command = command.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
                command = command.replace("BIGINT", "INTEGER")
                
            try:
                cursor.execute(command, params)
                conn.commit()
                return cursor.rowcount
            except Exception as e:
                logger.error(f"Error executing command: {command} with error: {str(e)}")
                raise
    
    def insert_dataframe(self, df: pd.DataFrame, table_name: str) -> int:
        """
        Insert a pandas DataFrame into a database table
        
        Args:
            df: DataFrame to insert
            table_name: Target table name
            
        Returns:
            Number of inserted rows
        """
        if df.empty:
            return 0
            
        with self.get_connection() as conn:
            # Create cursor
            cursor = conn.cursor()
            
            try:
                if "postgresql" in self.connection_string.lower():
                    from psycopg2.extras import execute_batch
                    
                    # Get column names and prepare data for batch insert
                    columns = list(df.columns)
                    placeholders = ','.join(['%s'] * len(columns))
                    column_names = ','.join([f'"{col}"' for col in columns])
                    
                    # Prepare insert statement with ON CONFLICT DO NOTHING
                    insert_query = f"""
                        INSERT INTO {table_name} ({column_names}) 
                        VALUES ({placeholders})
                        ON CONFLICT DO NOTHING
                    """
                    
                    # Convert DataFrame to list of tuples
                    data = [tuple(row) for row in df.values]
                    
                    # Execute batch insert
                    execute_batch(cursor, insert_query, data)
                else:
                    # SQLite implementation using executemany
                    columns = list(df.columns)
                    placeholders = ','.join(['?'] * len(columns))
                    column_names = ','.join([f'"{col}"' for col in columns])
                    
                    insert_query = f"""
                        INSERT OR IGNORE INTO {table_name} ({column_names}) 
                        VALUES ({placeholders})
                    """
                    
                    # Convert DataFrame to list of tuples
                    data = [tuple(row) for row in df.values]
                    
                    cursor.executemany(insert_query, data)
                
                conn.commit()
                return len(data)
            except Exception as e:
                logger.error(f"Error inserting dataframe: {str(e)}")
                raise

def get_db_manager() -> DatabaseManager:
    """
    Create and return a database manager instance
    
    Returns:
        DatabaseManager instance
    """
    from src.config.settings import settings
    
    # In production, you would use the actual database URL from settings
    connection_string = getattr(settings, 'DATABASE_URL', "postgresql://localhost/stock_analysis")
    
    try:
        return DatabaseManager(connection_string)
    except Exception as e:
        logger.warning(f"Could not connect to PostgreSQL: {str(e)}. Using SQLite fallback.")
        # Fallback to SQLite for local testing
        import os
        db_path = os.path.join(os.path.dirname(__file__), '..', '..', 'stock_data.db')
        return DatabaseManager(f"sqlite:///{db_path}")

def initialize_database():
    """
    Initialize the database with required tables
    
    This function should be run once to set up the database schema.
    """
    try:
        db_manager = get_db_manager()
        
        # Read and execute the database schema SQL file
        with open('src/config/database_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        # Split by semicolon to handle multiple statements (only for PostgreSQL)
        if "postgresql" in db_manager.connection_string.lower():
            statements = schema_sql.split(';')
            
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        db_manager.execute_command(statement)
                        logger.info(f"Executed: {statement[:50]}...")
                    except Exception as e:
                        logger.warning(f"Could not execute statement: {statement[:50]}... Error: {str(e)}")
        else:
            # For SQLite, we need to modify the schema
            sqlite_schema = """
                CREATE TABLE IF NOT EXISTS stocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol VARCHAR(20) UNIQUE NOT NULL,
                    name VARCHAR(255),
                    exchange VARCHAR(20),
                    sector VARCHAR(100),
                    industry VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS stock_prices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stock_id INTEGER REFERENCES stocks(id),
                    date DATE NOT NULL,
                    open_price DECIMAL(10, 2),
                    high_price DECIMAL(10, 2),
                    low_price DECIMAL(10, 2),
                    close_price DECIMAL(10, 2),
                    volume INTEGER,
                    adjusted_close DECIMAL(10, 2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(stock_id, date)
                );
                
                CREATE TABLE IF NOT EXISTS technical_indicators (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stock_id INTEGER REFERENCES stocks(id),
                    date DATE NOT NULL,
                    ma_5 DECIMAL(10, 2),
                    ma_10 DECIMAL(10, 2),
                    ma_20 DECIMAL(10, 2),
                    rsi DECIMAL(5, 2),
                    bb_upper DECIMAL(10, 2),
                    bb_middle DECIMAL(10, 2),
                    bb_lower DECIMAL(10, 2),
                    macd DECIMAL(10, 2),
                    macd_signal DECIMAL(10, 2),
                    price_change_pct DECIMAL(8, 4),
                    volume_ratio DECIMAL(10, 2),
                    volatility DECIMAL(8, 4),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(stock_id, date)
                );
                
                CREATE TABLE IF NOT EXISTS news_articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    link TEXT,
                    source_time_text VARCHAR(100),
                    published_datetime TIMESTAMP,
                    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    sentiment_score DECIMAL(5, 4) DEFAULT NULL,
                    relevance_score DECIMAL(5, 4) DEFAULT NULL
                );
                
                CREATE TABLE IF NOT EXISTS stock_news (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stock_id INTEGER REFERENCES stocks(id),
                    news_id INTEGER REFERENCES news_articles(id),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(stock_id, news_id)
                );
                
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stock_id INTEGER REFERENCES stocks(id),
                    prediction_date DATE NOT NULL,
                    predicted_price DECIMAL(10, 2),
                    actual_price DECIMAL(10, 2),
                    model_type VARCHAR(50),
                    confidence_score DECIMAL(5, 4),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE INDEX IF NOT EXISTS idx_stock_prices_date ON stock_prices(date);
                CREATE INDEX IF NOT EXISTS idx_stock_prices_stock_id ON stock_prices(stock_id);
                CREATE INDEX IF NOT EXISTS idx_technical_indicators_date ON technical_indicators(date);
                CREATE INDEX IF NOT EXISTS idx_news_articles_published_datetime ON news_articles(published_datetime);
                CREATE INDEX IF NOT EXISTS idx_predictions_prediction_date ON predictions(prediction_date);
            """
            
            # Execute each statement separately for SQLite
            statements = [s.strip() for s in sqlite_schema.split(';') if s.strip()]
            for statement in statements:
                try:
                    db_manager.execute_command(statement)
                    logger.info(f"Executed: {statement[:50]}...")
                except Exception as e:
                    logger.warning(f"Could not execute statement: {statement[:50]}... Error: {str(e)}")
                    
        logger.info("Database initialization completed")
        
    except FileNotFoundError:
        logger.error("Database schema file not found")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")

def main():
    """Main function for testing"""
    print("Database Manager Module")
    print("This module handles database connections and operations.")
    
    # Initialize the database
    initialize_database()

if __name__ == "__main__":
    main()