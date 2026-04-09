from rest_framework import serializers
from .models import Portfolio, PortfolioStock, PortfolioHistory
from stocks.models import Stock

class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['id', 'user', 'name', 'created_at', 'updated_at']
        read_only_fields = ['user']

class PortfolioStockSerializer(serializers.ModelSerializer):
    stock_symbol = serializers.CharField(source='stock.symbol', read_only=True)
    
    class Meta:
        model = PortfolioStock
        fields = ['id', 'portfolio', 'stock', 'stock_symbol', 'quantity', 'purchase_price', 'purchase_date', 'created_at']

class PortfolioHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioHistory
        fields = ['id', 'portfolio', 'date', 'value', 'created_at']