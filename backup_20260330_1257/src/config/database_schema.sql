-- Database Schema for Vietnamese Stock Analysis Project

-- Table for stock information
CREATE TABLE IF NOT EXISTS stocks (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255),
    exchange VARCHAR(20),
    sector VARCHAR(100),
    industry VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table for daily stock price data
CREATE TABLE IF NOT EXISTS stock_prices (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id),
    date DATE NOT NULL,
    open_price DECIMAL(10, 2),
    high_price DECIMAL(10, 2),
    low_price DECIMAL(10, 2),
    close_price DECIMAL(10, 2),
    volume BIGINT,
    adjusted_close DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, date)
);

-- Table for technical indicators
CREATE TABLE IF NOT EXISTS technical_indicators (
    id SERIAL PRIMARY KEY,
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

-- Table for news articles
CREATE TABLE IF NOT EXISTS news_articles (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    link TEXT,
    source_time_text VARCHAR(100),
    published_datetime TIMESTAMP,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score DECIMAL(5, 4) DEFAULT NULL,
    relevance_score DECIMAL(5, 4) DEFAULT NULL
);

-- Table for stock news associations (many-to-many relationship)
CREATE TABLE IF NOT EXISTS stock_news (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id),
    news_id INTEGER REFERENCES news_articles(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stock_id, news_id)
);

-- Table for model predictions
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    stock_id INTEGER REFERENCES stocks(id),
    prediction_date DATE NOT NULL,
    predicted_price DECIMAL(10, 2),
    actual_price DECIMAL(10, 2),
    model_type VARCHAR(50),
    confidence_score DECIMAL(5, 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_stock_prices_date ON stock_prices(date);
CREATE INDEX IF NOT EXISTS idx_stock_prices_stock_id ON stock_prices(stock_id);
CREATE INDEX IF NOT EXISTS idx_technical_indicators_date ON technical_indicators(date);
CREATE INDEX IF NOT EXISTS idx_news_articles_published_datetime ON news_articles(published_datetime);
CREATE INDEX IF NOT EXISTS idx_predictions_prediction_date ON predictions(prediction_date);

-- Trigger to update the updated_at timestamp for stocks table
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_stocks_updated_at 
BEFORE UPDATE ON stocks 
FOR EACH ROW 
EXECUTE PROCEDURE update_updated_at_column();