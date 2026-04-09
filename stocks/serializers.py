from rest_framework import serializers
from .models import Stock, StockPrice, StockAnalysis

class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = ['id', 'symbol', 'name', 'exchange', 'sector', 'created_at', 'updated_at']

class StockPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockPrice
        fields = ['id', 'stock', 'date', 'open_price', 'high_price', 'low_price', 'close_price', 'volume', 'created_at']

class StockAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockAnalysis
        fields = ['id', 'stock', 'date', 'moving_average_20', 'moving_average_50', 'rsi', 'macd', 'bollinger_upper', 'bollinger_lower', 'created_at']