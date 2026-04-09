import requests
import yfinance as yf
from django.shortcuts import render
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Stock, StockPrice, StockAnalysis
from .serializers import StockSerializer, StockPriceSerializer, StockAnalysisSerializer
import pandas as pd
from django.core.management import call_command
from io import StringIO
import sys

# Import prediction API components
try:
    from src.api.models import PredictionRequest
    from src.api.prediction_handler import prediction_handler
    PREDICTION_API_AVAILABLE = True
except ImportError:
    PREDICTION_API_AVAILABLE = False
    print("Warning: AI prediction API not available")

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_list(request):
    stocks = Stock.objects.all()
    serializer = StockSerializer(stocks, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_detail(request, symbol):
    try:
        stock = Stock.objects.get(symbol=symbol)
        serializer = StockSerializer(stock)
        return Response(serializer.data)
    except Stock.DoesNotExist:
        return Response({'error': 'Stock not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_prices(request, symbol):
    try:
        stock = Stock.objects.get(symbol=symbol)
        prices = StockPrice.objects.filter(stock=stock).order_by('-date')
        serializer = StockPriceSerializer(prices, many=True)
        return Response(serializer.data)
    except Stock.DoesNotExist:
        return Response({'error': 'Stock not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def fetch_stock_data(request, symbol):
    """
    Fetch stock data from Yahoo Finance
    """
    try:
        # Fetch data using yfinance
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="1y")
        
        # Get or create stock
        stock_obj, created = Stock.objects.get_or_create(
            symbol=symbol,
            defaults={
                'name': ticker.info.get('longName', symbol),
                'exchange': ticker.info.get('exchange', 'Unknown'),
                'sector': 'SSI' if 'bank' in ticker.info.get('industry', '').lower() else 'Cafe'
            }
        )
        
        # Save price data
        for date, row in hist.iterrows():
            StockPrice.objects.update_or_create(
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
        
        # Simple technical analysis (moving averages)
        hist['MA20'] = hist['Close'].rolling(window=20).mean()
        hist['MA50'] = hist['Close'].rolling(window=50).mean()
        
        # Save latest analysis
        if not hist.empty:
            latest = hist.iloc[-1]
            StockAnalysis.objects.update_or_create(
                stock=stock_obj,
                date=latest.name.date(),
                defaults={
                    'moving_average_20': round(latest['MA20'], 2) if not pd.isna(latest['MA20']) else None,
                    'moving_average_50': round(latest['MA50'], 2) if not pd.isna(latest['MA50']) else None,
                }
            )
        
        return Response({'status': 'success', 'message': f'Data fetched for {symbol}'})
    except Exception as e:
        return Response({'error': str(e)}, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_analysis(request, symbol):
    try:
        stock = Stock.objects.get(symbol=symbol)
        analyses = StockAnalysis.objects.filter(stock=stock).order_by('-date')
        serializer = StockAnalysisSerializer(analyses, many=True)
        return Response(serializer.data)
    except Stock.DoesNotExist:
        return Response({'error': 'Stock not found'}, status=404)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def train_models(request):
    """
    Train technical analysis models for specified stocks
    """
    try:
        days = request.data.get('days', 90)
        stock_symbols = request.data.get('stocks', [])
        
        # Capture command output
        old_stdout = sys.stdout
        sys.stdout = mystdout = StringIO()
        
        # Call training management command
        if stock_symbols:
            call_command('train_technical_models', days=days, stocks=','.join(stock_symbols))
        else:
            call_command('train_technical_models', days=days)
            
        sys.stdout = old_stdout
        output = mystdout.getvalue()
        
        return Response({
            'status': 'success',
            'message': f'Models trained successfully for {len(stock_symbols) if stock_symbols else "all"} stocks',
            'output': output
        })
    except Exception as e:
        # Restore stdout in case of error
        sys.stdout = old_stdout
        return Response({'error': str(e)}, status=400)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def predict_stock_prices(request):
    """
    Predict future stock prices using trained ML models
    
    Expected POST data:
    {
        "symbol": "SSI.VN",
        "days_ahead": 30,          # Optional (default: 30)
        "model_type": "transformer" # Optional ("rnn" or "transformer", default: "transformer")
    }
    
    Returns prediction data for the specified stock.
    """
    if not PREDICTION_API_AVAILABLE:
        return Response({
            'error': 'AI Prediction API not available',
            'message': 'The AI prediction system is not properly configured'
        }, status=503)
        
    try:
        # Extract request parameters
        symbol = request.data.get('symbol')
        days_ahead = request.data.get('days_ahead', 30)
        model_type = request.data.get('model_type', 'transformer')
        
        if not symbol:
            return Response({
                'error': 'Missing required parameter',
                'message': '"symbol" is required'
            }, status=400)
            
        # Validate model type
        if model_type not in ['rnn', 'transformer']:
            return Response({
                'error': 'Invalid model type',
                'message': f'Valid model types are: "rnn", "transformer"'
            }, status=400)
        
        # Create prediction request object
        pred_request = PredictionRequest(
            symbol=symbol,
            days_ahead=days_ahead,
            model_type=model_type
        )
        
        # Generate predictions using the handler
        response = prediction_handler.predict(pred_request)
        
        # Convert to JSON-serializable format
        serialized_predictions = []
        for pred in response.predictions:
            serialized_predictions.append({
                'date': pred.date.isoformat(),
                'predicted_price': float(pred.predicted_price),
                'confidence_interval_lower': float(pred.confidence_interval_lower),
                'confidence_interval_upper': float(pred.confidence_interval_upper)
            })
        
        return Response({
            'symbol': response.symbol,
            'request_date': response.request_date.isoformat(),
            'days_ahead': response.days_ahead,
            'model_type': response.model_type,
            'accuracy_score': float(response.accuracy_score) if response.accuracy_score else None,
            'confidence_level': float(response.confidence_level),
            'predictions': serialized_predictions
        })
        
    except ValueError as e:
        return Response({
            'error': 'Invalid request',
            'message': str(e)
        }, status=400)
    except Exception as e:
        return Response({
            'error': 'Prediction failed',
            'message': str(e)
        }, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def model_performance(request, symbol):
    """
    Get performance metrics for all trained models on a specific stock
    
    Args:
        symbol (str): Stock symbol
        
    Returns:
        Performance data for each available model type
    """
    if not PREDICTION_API_AVAILABLE:
        return Response({
            'error': 'AI Prediction API not available',
            'message': 'The AI prediction system is not properly configured'
        }, status=503)
        
    try:
        performances = prediction_handler.get_model_performance(symbol)
        
        serialized_performances = []
        for perf in performances:
            serialized_performances.append({
                'model_type': perf.model_type,
                'symbol': perf.symbol,
                'mse': float(perf.mse),
                'mae': float(perf.mae),
                'r2_score': float(perf.r2_score),
                'last_trained': perf.last_trained.isoformat()
            })
            
        return Response(serialized_performances)
        
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve model performance',
            'message': str(e)
        }, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def compare_models(request, symbol):
    """
    Compare all available models for a specific stock
    
    Args:
        symbol (str): Stock symbol
        
    Returns:
        Comparison data showing which model performs better
    """
    if not PREDICTION_API_AVAILABLE:
        return Response({
            'error': 'AI Prediction API not available',
            'message': 'The AI prediction system is not properly configured'
        }, status=503)
        
    try:
        comparison = prediction_handler.compare_models(symbol)
        
        serialized_comparison = {}
        for model_type, perf in comparison.items():
            serialized_comparison[model_type] = {
                'mse': float(perf.mse),
                'mae': float(perf.mae),
                'r2_score': float(perf.r2_score),
                'last_trained': perf.last_trained.isoformat()
            }
            
        return Response({
            'symbol': symbol,
            'comparison': serialized_comparison
        })
        
    except Exception as e:
        return Response({
            'error': 'Failed to compare models',
            'message': str(e)
        }, status=500)