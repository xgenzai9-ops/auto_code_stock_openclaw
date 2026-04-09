import yfinance as yf
from django.core.management.base import BaseCommand
from stocks.models import Stock, StockPrice

class Command(BaseCommand):
    help = 'Fetch stock data for all tracked stocks'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=30, 
                          help='Number of days of historical data to fetch (default: 30)')

    def handle(self, *args, **options):
        # List of SSI and café related stocks to track
        stock_symbols = [
            'SSI.VN',     # Saigon Securities Inc.
            'HCM.VN',     # HCMC Securities Corp
            'VCI.VN',     # Viet Capital Securities
            'SHS.VN',     # SHS Securities Corp
            
            # Café/Agribusiness related stocks
            'TRC.VN',     # Trung Nguyen Coffee
            'CTG.VN',     # Cà Phê TRUNG NGUYÊN (some references)
            
            # Related consumer goods that might be affected by café industry trends
            'MSN.VN',     # Vinamilk (dairy products often consumed with coffee)
        ]
        
        days = options['days']
        
        for symbol in stock_symbols:
            try:
                self.stdout.write(f'Fetching data for {symbol}...')
                
                # Fetch data using yfinance
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period=f"{days}d")
                
                if hist.empty:
                    self.stdout.write(self.style.WARNING(f'No data found for {symbol}'))
                    continue
                
                # Get or create stock
                stock_obj, created = Stock.objects.get_or_create(
                    symbol=symbol,
                    defaults={
                        'name': ticker.info.get('longName', symbol),
                        'exchange': ticker.info.get('exchange', 'Unknown'),
                        'sector': 'SSI' if 'bank' in ticker.info.get('industry', '').lower() or 'security' in ticker.info.get('sector', '').lower() else 'Cafe'
                    }
                )
                
                # Save price data
                count = 0
                for date, row in hist.iterrows():
                    _, created = StockPrice.objects.update_or_create(
                        stock=stock_obj,
                        date=date.date(),
                        defaults={
                            'open_price': round(row['Open'], 2),
                            'high_price': round(row['High'], 2),
                            'low_price': round(row['Low'], 2),
                            'close_price': round(row['Close'], 2),
                            'volume': row['Volume']
                        }
                    )
                    if created:
                        count += 1
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully fetched {len(hist)} records for {symbol} ({count} new)'
                    )
                )
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error fetching data for {symbol}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('Finished fetching all stock data'))