from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Portfolio, PortfolioStock, PortfolioHistory
from stocks.models import Stock
from .serializers import PortfolioSerializer, PortfolioStockSerializer, PortfolioHistorySerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def portfolio_list(request):
    portfolios = Portfolio.objects.filter(user=request.user)
    serializer = PortfolioSerializer(portfolios, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_portfolio(request):
    data = request.data
    data['user'] = request.user.id
    serializer = PortfolioSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def portfolio_detail(request, portfolio_id):
    try:
        portfolio = Portfolio.objects.get(id=portfolio_id, user=request.user)
        serializer = PortfolioSerializer(portfolio)
        return Response(serializer.data)
    except Portfolio.DoesNotExist:
        return Response({'error': 'Portfolio not found'}, status=404)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_stock_to_portfolio(request, portfolio_id):
    try:
        portfolio = Portfolio.objects.get(id=portfolio_id, user=request.user)
        
        # Get stock
        stock_symbol = request.data.get('stock_symbol')
        quantity = request.data.get('quantity')
        purchase_price = request.data.get('purchase_price')
        purchase_date = request.data.get('purchase_date')
        
        try:
            stock = Stock.objects.get(symbol=stock_symbol)
        except Stock.DoesNotExist:
            return Response({'error': 'Stock not found'}, status=404)
        
        # Add stock to portfolio
        portfolio_stock = PortfolioStock(
            portfolio=portfolio,
            stock=stock,
            quantity=quantity,
            purchase_price=purchase_price,
            purchase_date=purchase_date
        )
        portfolio_stock.save()
        
        serializer = PortfolioStockSerializer(portfolio_stock)
        return Response(serializer.data, status=201)
    except Portfolio.DoesNotExist:
        return Response({'error': 'Portfolio not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def portfolio_stocks(request, portfolio_id):
    try:
        portfolio = Portfolio.objects.get(id=portfolio_id, user=request.user)
        stocks = PortfolioStock.objects.filter(portfolio=portfolio)
        serializer = PortfolioStockSerializer(stocks, many=True)
        return Response(serializer.data)
    except Portfolio.DoesNotExist:
        return Response({'error': 'Portfolio not found'}, status=404)