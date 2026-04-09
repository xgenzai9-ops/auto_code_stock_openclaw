import React, { useState, useEffect } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const ModelTrainingDashboard = () => {
  const [stocks, setStocks] = useState([]);
  const [selectedStock, setSelectedStock] = useState(null);
  const [stockData, setStockData] = useState([]);
  const [analysisData, setAnalysisData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [trainingStatus, setTrainingStatus] = useState('');
  const [daysRange, setDaysRange] = useState(90);

  // Mock data for demonstration
  useEffect(() => {
    // Set up mock stocks
    const mockStocks = [
      { id: 1, symbol: 'SSI.VN', name: 'Saigon Securities Incorporated' },
      { id: 2, symbol: 'TRC.VN', name: 'Trung Nguyen Corp' },
      { id: 3, symbol: 'HCM.VN', name: 'Ho Chi Minh City Import Export Commercial Joint Stock Bank' }
    ];
    
    setStocks(mockStocks);
    
    // Select first stock by default
    if (mockStocks.length > 0 && !selectedStock) {
      handleSelectStock(mockStocks[0].symbol);
    }
  }, []);

  const handleSelectStock = async (symbol) => {
    setSelectedStock(symbol);
    await fetchMockData(symbol);
  };

  const fetchMockData = async (symbol) => {
    setLoading(true);
    
    // Simulate API delay
    setTimeout(() => {
      // Generate mock stock data
      const mockStockData = generateMockStockData(symbol, daysRange);
      setStockData(mockStockData);
      
      // Generate mock analysis data
      const mockAnalysisData = generateMockAnalysisData(symbol, daysRange);
      setAnalysisData(mockAnalysisData);
      
      setLoading(false);
    }, 800);
  };

  const generateMockStockData = (symbol, days) => {
    const data = [];
    let basePrice = symbol === 'SSI.VN' ? 25.50 : symbol === 'TRC.VN' ? 18.75 : 32.40;
    
    for (let i = days - 1; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      
      // Add some random fluctuation
      const change = (Math.random() - 0.5) * 2;
      basePrice += change;
      
      // Ensure price doesn't go negative
      if (basePrice < 1) basePrice = 1 + Math.random() * 5;
      
      data.push({
        id: i,
        date: date.toISOString().split('T')[0],
        close_price: basePrice.toFixed(2),
        open_price: (basePrice - (Math.random() * 0.5)).toFixed(2),
        high_price: (basePrice + Math.random()).toFixed(2),
        low_price: (basePrice - Math.random()).toFixed(2),
        volume: Math.floor(Math.random() * 1000000) + 500000
      });
    }
    
    return data;
  };

  const generateMockAnalysisData = (symbol, days) => {
    const data = [];
    
    for (let i = days - 1; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      
      // Generate technical indicators with some correlation to price
      const basePrice = symbol === 'SSI.VN' ? 25.50 : symbol === 'TRC.VN' ? 18.75 : 32.40;
      const ma20Value = basePrice + (Math.random() - 0.5) * 3;
      const rsiValue = 30 + Math.random() * 60; // RSI between 30-90
      
      data.push({
        id: i,
        date: date.toISOString().split('T')[0],
        moving_average_20: ma20Value.toFixed(2),
        moving_average_50: (ma20Value + (Math.random() - 0.5)).toFixed(2),
        rsi: rsiValue.toFixed(2),
        macd: ((Math.random() - 0.5) * 2).toFixed(2)
      });
    }
    
    return data;
  };

  const handleTrainModel = async () => {
    setTrainingStatus('Training in progress...');
    
    // Simulate training process
    setTimeout(() => {
      setTrainingStatus('Training completed successfully!');
      
      // Refresh the analysis data with new mock data
      fetchMockData(selectedStock);
      
      // Clear status after 5 seconds
      setTimeout(() => {
        setTrainingStatus('');
      }, 3000);
    }, 2000);
  };

  const prepareChartData = () => {
    if (!stockData.length || !analysisData.length) return null;
    
    // Prepare price data (take only the last N days for better visualization)
    const displayDays = Math.min(60, stockData.length);
    const recentStockData = stockData.slice(-displayDays);
    const dates = recentStockData.map(item => item.date);
    const prices = recentStockData.map(item => parseFloat(item.close_price));
    
    // Prepare analysis indicators (take only values that match dates)
    const ma20Values = [];
    
    for (let i = 0; i < recentStockData.length; i++) {
      const date = recentStockData[i].date;
      const analysisItemIndex = analysisData.findIndex(item => item.date === date);
      
      if (analysisItemIndex !== -1) {
        ma20Values.push(
          analysisData[analysisItemIndex].moving_average_20 !== null ? 
          parseFloat(analysisData[analysisItemIndex].moving_average_20) : null
        );
      } else {
        ma20Values.push(null);
      }
    }
    
    return {
      labels: dates,
      datasets: [
        {
          label: `${selectedStock} Price`,
          data: prices,
          borderColor: 'rgb(75, 192, 192)',
          backgroundColor: 'rgba(75, 192, 192, 0.2)',
          tension: 0.3
        },
        {
          label: '20-Day Moving Average',
          data: ma20Values,
          borderColor: 'rgb(255, 99, 132)',
          backgroundColor: 'rgba(255, 99, 132, 0.4)',
          borderDash: [5, 8]
        }
      ]
    };
  };

  const prepareRSIChartData = () => {
    if (!analysisData.length) return null;
    
    // Take only the last N days for better visualization
    const displayDays = Math.min(60, analysisData.length);
    const recentAnalysisData = analysisData.slice(-displayDays);
    const dates = recentAnalysisData.map(item => item.date);
    const rsiValues = recentAnalysisData.map(item => 
      item.rsi !== null ? parseFloat(item.rsi) : null
    );
    
    return {
      labels: dates,
      datasets: [
        {
          label: 'RSI',
          data: rsiValues,
          borderColor: 'rgb(153, 102, 255)',
          backgroundColor: 'rgba(153, 102, 255, 0.6)',
          tension: 0.3
        },
        {
          label: 'Overbought (70)',
          data: Array(dates.length).fill(70),
          borderColor: 'rgb(245, 92, 92)', // Red color for overbought line
          borderDash: [5, 8],
          pointRadius: 1,
          fill: false
        },
        {
          label: 'Oversold (30)',
          data: Array(dates.length).fill(30),
          borderColor: 'rgb(76, 172, 79)', // Green color for oversold line
          borderDash: [5, 8],
          pointRadius: 4,
          fill: false
        }
      ]
    };
  };

  const chartData = prepareChartData();
  const rsiChartData = prepareRSIChartData();

  const priceChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `${selectedStock} Price with Technical Indicators`,
        font: {
          size: 16
        }
      },
    },
    scales: {
      x: {
        grid: {
          display: false
        }
      },
      y: {
        beginAtZero: false
      }
    }
  };

  const rsiChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `${selectedStock} Relative Strength Index (RSI)`,
        font: {
          size: 16
        }
      },
    },
    scales: {
      y: {
        min: 0,
        max: 80,
        ticks: {
          stepSize: 20
        }
      }
    }
  };

  return (
    <div className="model-training-dashboard">
      <h1>Model Training & Visualization Dashboard</h1>
      
      {/* Controls */}
      <div className="dashboard-controls">
        <div className="control-group">
          <label htmlFor="days-range">Days of History:</label>
          <select 
            id="days-range" 
            value={daysRange} 
            onChange={(e) => {
              setDaysRange(parseInt(e.target.value));
              if (selectedStock) {
                fetchMockData(selectedStock);
              }
            }}
          >
            <option value={30}>30 Days</option>
            <option value={60}>60 Days</option>
            <option value={90}>90 Days</option>
            <option value={180}>180 Days</option>
          </select>
        </div>
        
        <div className="control-group">
          <label htmlFor="stock-select">Select Stock:</label>
          <select 
            id="stock-select" 
            value={selectedStock || ''} 
            onChange={(e) => handleSelectStock(e.target.value)}
          >
            {stocks.map(stock => (
              <option key={stock.id} value={stock.symbol}>
                {stock.symbol} - {stock.name}
              </option>
            ))}
          </select>
        </div>
        
        <button onClick={handleTrainModel} disabled={loading || !selectedStock}>
          Train Model
        </button>
      </div>
      
      {/* Training Status */}
      {trainingStatus && (
        <div className={`training-status ${trainingStatus.includes('Error') ? 'error' : ''}`}>
          {trainingStatus}
        </div>
      )}
      
      {/* Charts */}
      {chartData && (
        <div className="chart-section">
          <h2>Price Chart with Moving Averages</h2>
          <Line data={chartData} options={priceChartOptions} />
          
          {/* Technical Analysis Summary */}
          <div className="analysis-summary">
            {stockData.length > 0 && analysisData.length > 1 && (
              <>
                <p><strong>Current Price:</strong> ${parseFloat(stockData[stockData.length - 1].close_price).toFixed(2)}</p>
                <p><strong>Moving Average (20-day):</strong> ${analysisData[analysisData.length - 1]?.moving_average_20 || 'N/A'}</p>
                
                {/* Simple buy/sell signal based on price vs MA */}
                {analysisData[analysisData.length - 1] && parseFloat(stockData[stockData.length - 1].close_price) > 
                 parseFloat(analysisData[analysisData.length - 1].moving_average_20) ? (
                  <p className="signal buy">📈 <strong>Buy Signal:</strong> Price above moving average</p>
                ) : (
                  <p className="signal sell">📉 <strong>Sell Signal:</strong> Price below moving average</p>
                )}
              </>
            )}
          </div>
        </div>
      )}
      
      {rsiChartData && (
        <div className="chart-section">
          <h2>RSI Analysis</h2>
          <Line data={rsiChartData} options={rsiChartOptions} />
          
          {/* RSI Summary */}
          <div className="analysis-summary">
            {analysisData.length > 0 && analysisData[analysisData.length - 1]?.rsi && (
              <>
                <p><strong>Current RSI:</strong> {parseFloat(analysisData[analysisData.length - 1].rsi).toFixed(2)}</p>
                
                {/* RSI signal interpretation */}
                {parseFloat(analysisData[analysisData.length - 1].rsi) > 70 ? (
                  <p className="signal sell">🔴 <strong>Overbought:</strong> Consider selling</p>
                ) : parseFloat(analysisData[analysisData.length - 1].rsi) < 30 ? (
                  <p className="signal buy">🟢 <strong>Oversold:</strong> Consider buying</p>
                ) : (
                  <p className="signal neutral">⚪️ <strong>Neutral:</strong> Market is balanced</p>
                )}
              </>
            )}
          </div>
        </div>
      )}
      
      {/* Stock List */}
      <div className="stock-list">
        <h2>All Tracked Stocks</h2>
        <ul>
          {stocks.map((stock) => (
            <li 
              key={stock.id} 
              onClick={() => handleSelectStock(stock.symbol)}
              className={selectedStock === stock.symbol ? 'active' : ''}
            >
              <strong>{stock.symbol}</strong> - {stock.name}
              
              {/* Simple indicators for quick overview */}
              <div className="quick-indicators">
                <span className="indicator">📊</span>
                <span className="indicator">📈</span>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default ModelTrainingDashboard;