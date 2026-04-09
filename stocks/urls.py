from django.urls import path
from . import views

urlpatterns = [
    path('api/stocks/', views.stock_list, name='stock-list'),
    path('api/stocks/<str:symbol>/', views.stock_detail, name='stock-detail'),
    path('api/stocks/<str:symbol>/prices/', views.stock_prices, name='stock-prices'),
    path('api/stocks/fetch/<str:symbol>/', views.fetch_stock_data, name='fetch-stock-data'),
    path('api/analysis/<str:symbol>/', views.stock_analysis, name='stock-analysis'),
    path('api/train/', views.train_models, name='train-models'),
    
    # New AI Prediction API endpoints
    path('api/predict/', views.predict_stock_prices, name='predict-stock-prices'),
    path('api/performance/<str:symbol>/', views.model_performance, name='model-performance'),
    path('api/compare/<str:symbol>/', views.compare_models, name='compare-models'),
]