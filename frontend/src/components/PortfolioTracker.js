import React, { useState, useEffect } from 'react';

const PortfolioTracker = () => {
  const [portfolios, setPortfolios] = useState([]);
  const [selectedPortfolio, setSelectedPortfolio] = useState(null);
  const [portfolioStocks, setPortfolioStocks] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newStock, setNewStock] = useState({
    stock_symbol: '',
    quantity: '',
    purchase_price: '',
    purchase_date: ''
  });

  // Fetch portfolios
  useEffect(() => {
    fetchPortfolios();
  }, []);

  const fetchPortfolios = async () => {
    try {
      const response = await fetch('/api/portfolios/');
      if (response.ok) {
        const data = await response.json();
        setPortfolios(data);
      }
    } catch (error) {
      console.error('Error fetching portfolios:', error);
    }
  };

  const fetchPortfolioStocks = async (portfolioId) => {
    try {
      const response = await fetch(`/api/portfolios/${portfolioId}/stocks/`);
      if (response.ok) {
        const data = await response.json();
        setPortfolioStocks(data);
        setSelectedPortfolio(portfolioId);
      }
    } catch (error) {
      console.error('Error fetching portfolio stocks:', error);
    }
  };

  const createPortfolio = async (portfolioName) => {
    try {
      const response = await fetch('/api/portfolios/create/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name: portfolioName }),
      });
      
      if (response.ok) {
        fetchPortfolios(); // Refresh portfolios list
      }
    } catch (error) {
      console.error('Error creating portfolio:', error);
    }
  };

  const handleAddStock = async (e) => {
    e.preventDefault();
    
    if (!selectedPortfolio) return;
    
    try {
      const response = await fetch(`/api/portfolios/${selectedPortfolio}/add_stock/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newStock),
      });
      
      if (response.ok) {
        setNewStock({
          stock_symbol: '',
          quantity: '',
          purchase_price: '',
          purchase_date: ''
        });
        setShowAddForm(false);
        fetchPortfolioStocks(selectedPortfolio); // Refresh stocks list
      }
    } catch (error) {
      console.error('Error adding stock to portfolio:', error);
    }
  };

  return (
    <div className="portfolio-tracker">
      <h1>Portfolio Tracker</h1>
      
      {/* Portfolio Selection */}
      <div className="portfolio-selection">
        <h2>Your Portfolios</h2>
        <ul>
          {portfolios.map((portfolio) => (
            <li 
              key={portfolio.id} 
              onClick={() => fetchPortfolioStocks(portfolio.id)}
              className={selectedPortfolio === portfolio.id ? 'selected' : ''}
            >
              {portfolio.name}
            </li>
          ))}
        </ul>
        
        <button onClick={() => {
          const name = prompt('Enter portfolio name:');
          if (name) createPortfolio(name);
        }}>
          Create New Portfolio
        </button>
      </div>

      {/* Add Stock Form */}
      {selectedPortfolio && (
        <div className="add-stock-form">
          <button onClick={() => setShowAddForm(!showAddForm)}>
            {showAddForm ? 'Cancel' : 'Add Stock to Portfolio'}
          </button>
          
          {showAddForm && (
            <form onSubmit={handleAddStock}>
              <input
                type="text"
                placeholder="Stock Symbol (e.g., SSI)"
                value={newStock.stock_symbol}
                onChange={(e) => setNewStock({...newStock, stock_symbol: e.target.value})}
                required
              />
              <input
                type="number"
                step="0.01"
                placeholder="Quantity"
                value={newStock.quantity}
                onChange={(e) => setNewStock({...newStock, quantity: e.target.value})}
                required
              />
              <input
                type="number"
                step="0.01"
                placeholder="Purchase Price"
                value={newStock.purchase_price}
                onChange={(e) => setNewStock({...newStock, purchase_price: e.target.value})}
                required
              />
              <input
                type="date"
                placeholder="Purchase Date"
                value={newStock.purchase_date}
                onChange={(e) => setNewStock({...newStock, purchase_date: e.target.value})}
                required
              />
              <button type="submit">Add Stock</button>
            </form>
          )}
        </div>
      )}

      {/* Portfolio Stocks */}
      {selectedPortfolio && (
        <div className="portfolio-stocks">
          <h2>Portfolio Holdings</h2>
          {portfolioStocks.length === 0 ? (
            <p>No stocks in this portfolio yet.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Symbol</th>
                  <th>Quantity</th>
                  <th>Purchase Price</th>
                  <th>Purchase Date</th>
                  <th>Current Value</th>
                </tr>
              </thead>
              <tbody>
                {portfolioStocks.map((stock) => (
                  <tr key={stock.id}>
                    <td>{stock.stock_symbol}</td>
                    <td>{stock.quantity}</td>
                    <td>${stock.purchase_price}</td>
                    <td>{stock.purchase_date}</td>
                    <td>-</td> {/* Would need real-time data to calculate this */}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
};

export default PortfolioTracker;