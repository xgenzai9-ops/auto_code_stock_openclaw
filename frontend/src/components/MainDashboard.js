import React, { useState } from 'react';
import StockDashboard from './StockDashboard';
import ModelTrainingDashboard from './ModelTrainingDashboard';
import PredictionDashboard from './PredictionDashboard';

const MainDashboard = () => {
  const [activeTab, setActiveTab] = useState('stock');

  return (
    <div className="main-dashboard">
      {/* Header */}
      <header className="dashboard-header">
        <h1>Vietnamese Stock Analysis & Tracking System</h1>
        <p>AI-powered stock tracking with technical analysis and machine learning predictions</p>
      </header>
      
      {/* Tab Navigation */}
      <nav className="tab-navigation">
        <button 
          className={activeTab === 'stock' ? 'active' : ''}
          onClick={() => setActiveTab('stock')}
        >
          📈 Stock Tracking
        </button>
        <button 
          className={activeTab === 'training' ? 'active' : ''}
          onClick={() => setActiveTab('training')}
        >
          🧠 Model Training & Visualization
        </button>
        <button 
          className={activeTab === 'prediction' ? 'active' : ''}
          onClick={() => setActiveTab('prediction')}
        >
          🔮 AI Predictions
        </button>
      </nav>
      
      {/* Tab Content */}
      <main className="tab-content">
        {activeTab === 'stock' && (
          <StockDashboard />
        )}
        
        {activeTab === 'training' && (
          <ModelTrainingDashboard />
        )}
        
        {activeTab === 'prediction' && (
          <PredictionDashboard />
        )}
      </main>
      
      {/* Footer */}
      <footer className="dashboard-footer">
        <p>Vietnamese Stock Analysis System v1.0 | AI-Powered Predictions</p>
      </footer>
    </div>
  );
};

export default MainDashboard;