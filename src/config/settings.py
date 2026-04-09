import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # Yahoo Finance settings
    YAHOO_FINANCE_BASE_URL = "https://query1.finance.yahoo.com"
    
    # Google News settings
    GOOGLE_NEWS_BASE_URL = "https://news.google.com"
    
    # Database settings
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/stock_analysis")
    
    # API settings
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))
    
    # Model settings
    MODEL_SAVE_PATH = os.getenv("MODEL_SAVE_PATH", "./models")
    
    # Vietnamese stock exchanges
    VIETNAM_STOCK_EXCHANGES = [
        "HOSE",  # Ho Chi Minh Stock Exchange
        "HNX",   # Hanoi Stock Exchange
        "UPCOM"  # Unlisted Public Company Market
    ]

settings = Settings()