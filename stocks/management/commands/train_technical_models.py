import pandas as pd
import numpy as np
from django.core.management.base import BaseCommand
from django.db.models import OuterRef, Subquery
from stocks.models import Stock, StockPrice, StockAnalysis

class Command(BaseCommand):
    help = 'Train technical analysis models and calculate indicators for stock data'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=90,
                          help='Number of days of historical data to use for training (default: 90)')
        parser.add_argument('--stocks', type=str, default='',
                          help='Comma-separated list of stock symbols to train (default: all)')

    def handle(self, *args, **options):
        # Get stocks to process
        if options['stocks']:
            stock_symbols = [s.strip() for s in options['stocks'].split(',')]
            stocks = Stock.objects.filter(symbol__in=stock_symbols)
        else:
            stocks = Stock.objects.all()

        days = options['days']
        
        self.stdout.write(f'Training models for {stocks.count()} stocks using {days} days of data...')
        
        for stock in stocks:
            try:
                self.stdout.write(f'Processing {stock.symbol}...')
                
                # Get historical price data
                prices = StockPrice.objects.filter(
                    stock=stock
                ).order_by('-date')[:days]
                
                if not prices.exists():
                    self.stdout.write(self.style.WARNING(f'No price data found for {stock.symbol}'))
                    continue
                
                # Convert to DataFrame for technical analysis
                df_data = []
                for price in prices:
                    df_data.append({
                        'date': price.date,
                        'open': float(price.open_price),
                        'high': float(price.high_price),
                        'low': float(price.low_price),
                        'close': float(price.close_price),
                        'volume': int(price.volume)
                    })
                
                # Sort by date ascending for technical analysis
                df = pd.DataFrame(df_data).sort_values('date').reset_index(drop=True)
                
                if len(df) < 20:  # Need at least 20 data points for meaningful indicators
                    self.stdout.write(self.style.WARNING(f'Insufficient data for {stock.symbol} (need at least 20 days)'))
                    continue
                
                # Calculate technical indicators
                df = self.calculate_indicators(df)
                
                # Save analysis results to database
                saved_count = 0
                for _, row in df.iterrows():
                    if pd.notna(row['rsi']):  # Only save rows with calculated indicators
                        StockAnalysis.objects.update_or_create(
                            stock=stock,
                            date=row['date'],
                            defaults={
                                'moving_average_20': round(row['ma_20'], 2) if pd.notna(row['ma_20']) else None,
                                'moving_average_50': round(row['ma_50'], 2) if pd.notna(row['ma_50']) else None,
                                'rsi': round(row['rsi'], 2) if pd.notna(row['rsi']) else None,
                                'macd': round(row['macd'], 2) if pd.notna(row['macd']) else None,
                                'bollinger_upper': round(row['bb_upper'], 2) if pd.notna(row['bb_upper']) else None,
                                'bollinger_lower': round(row['bb_lower'], 2) if pd.notna(row['bb_lower']) else None
                            }
                        )
                        saved_count += 1
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully trained model for {stock.symbol} ({saved_count} analysis records)'
                    )
                )
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error training model for {stock.symbol}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('Finished training all models'))

    def calculate_indicators(self, df):
        """
        Calculate various technical indicators using pandas
        """
        # Moving averages
        df['ma_20'] = df['close'].rolling(window=20).mean()
        df['ma_50'] = df['close'].rolling(window=50).mean()
        
        # RSI calculation
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD calculation
        exp1 = df['close'].ewm(span=12).mean()
        exp2 = df['close'].ewm(span=26).mean()
        df['macd'] = exp1 - exp2
        df['signal_line'] = df['macd'].ewm(span=9).mean()
        
        # Bollinger Bands calculation
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        return df