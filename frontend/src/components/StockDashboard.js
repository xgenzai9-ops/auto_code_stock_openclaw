import React, { useState, useEffect } from 'react';
import StockChart from './StockChart';

const StockDashboard = () => {
  const [stocks, setStocks] = useState([]);
  const [selectedStock, setSelectedStock] = useState(null);
  const [stockData, setStockData] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchStocks();
    
    // Set default stock if none selected
    setTimeout(() => {
      if (stocks.length > 0 && !selectedStock) {
        handleSelectStock(stocks[0].symbol);
      }
    }, 1000);
  }, []);

  const fetchStocks = async () => {
    try {
      setLoading(true);
      // Simulating API call - in a real app this would be:
      // const response = await fetch('/api/stocks/');
      // const data = await response.json();
      
      // For demo purposes, using mock data
      const mockStocks = [
        { id: 1, symbol: 'SSI.VN', name: 'Saigon Securities Incorporated' },
        { id: 2, symbol: 'TRC.VN', name: 'Trung Nguyen Corp' },
        { id: 3, symbol: 'HCM.VN', name: 'Ho Chi Minh City Import Export Commercial Joint Stock Bank' }
      ];
      
      setStocks(mockStocks);
    } catch (error) {
      console.error('Error fetching stocks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectStock = async (symbol) => {
    setSelectedStock(symbol);
    
    try {
      setLoading(true);
      
      // Simulating API call - in a real app this would be:
      // const response = await fetch(`/api/stocks/${symbol}/prices/?limit=30`);
      // const data = await response.json();
      
      // For demo purposes, generating mock stock data
      const mockData = generateMockStockData(symbol, 60);
      setStockData(mockData);
    } catch (error) {
      console.error('Error fetching stock data:', error);
    } finally {
      setLoading(false);
    }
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

  const fetchRealStockData = async () => {
    if (!selectedStock) return;
    
    try {
      setLoading(true);
      
      // In a real implementation, this would call your backend API:
      // await fetch(`/api/stocks/fetch/${selectedStock}/`);
      
      // For demo purposes, we'll just refresh with new mock data
      const newData = generateMockStockData(selectedStock, 60);
      setStockData(newData);
    } catch (error) {
      console.error('Error fetching real stock data:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="stock-dashboard">
      <h1>Stock Tracker Dashboard</h1>
      
      {/* Controls */}
      <div className="dashboard-controls">
        <div className="control-group">
          <label htmlFor="stock-select">Select Stock:</label>
          <select 
            id="stock-select" 
            value={selectedStock || ''} 
            onChange={(e) => handleSelectStock(e.target.value)}
            disabled={loading}
          >
            <option value="">Choose a stock...</option>
            {stocks.map(stock => (
              <option key={stock.id} value={stock.symbol}>
                {stock.symbol} - {stock.name}
              </option>
            ))}
          </select>
        </div>
        
        <button onClick={fetchRealStockData} disabled={loading || !selectedStock}>
          {loading ? 'Loading...' : 'Refresh Data'}
        </button>
      </div>
      
      {/* Stock Chart */}
      {selectedStock && stockData.length > 0 ? (
        <div className="chart-section">
          <h2>{selectedStock} Price History</h2>
          <StockChart stockData={stockData} symbol={selectedStock} />
          
          {/* Summary Stats */}
          <div className="summary-stats">
            {stockData.length > 0 && (
              <>
                <p><strong>Current Price:</strong> ${parseFloat(stockData[stockData.length - 1].close_price).toFixed(2)}</p>
                <p><strong>Highest (30 days):</strong> ${Math.max(...stockData.slice(-30).map(d => parseFloat(d.close_price))).toFixed(2)}</p>
                <p><strong>Lowest (30 days):</strong> ${Math.min(...stockData.slice(-30).map(d => parseFloat(d.close_price))).toFixed(2)}</p>
              </>
            )}
          </div>
        </div>
      ) : (
        <div className="placeholder">
          {loading ? (
            <p>Loading stock data...</p>
          ) : selectedStock ? (
            <p>No data available for {selectedStock}</p>
          ) : (
            <p>Please select a stock to view its chart</p>
          )}
        </div>
      )}
      
      {/* Stock List */}
      <div className="stock-list">
        <h2>Tracked Stocks</h2>
        <ul>
          {stocks.map((stock) => (
            <li 
              key={stock.id} 
              onClick={() => handleSelectStock(stock.symbol)}
              className={selectedStock === stock.symbol ? 'active' : ''}
            >
              <strong>{stock.symbol}</strong> - {stock.name}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default StockDashboard;