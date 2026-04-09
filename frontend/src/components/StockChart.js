import React from 'react';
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

const StockChart = ({ stockData, symbol }) => {
  if (!stockData || stockData.length === 0) {
    return <div>No data available for chart</div>;
  }

  // Prepare the chart data - use only last 60 days for better visualization
  const displayDays = Math.min(30, stockData.length);
  const recentStockData = stockData.slice(-displayDays);
  
  const dates = recentStockData.map(item => item.date);
  const prices = recentStockData.map(item => parseFloat(item.close_price));
  const highPrices = recentStockData.map(item => parseFloat(item.high_price));
  const lowPrices = recentStockData.map(item => parseFloat(item.low_price));

  const data = {
    labels: dates,
    datasets: [
      {
        label: `${symbol} Price`,
        data: prices,
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.4)',
        tension: 0.3
      },
      {
        label: 'High Price',
        data: highPrices,
        borderColor: 'rgb(153, 102, 255)',
        backgroundColor: 'rgba(153, 102, 255, 0.4)',
        borderDash: [5, 8],
        pointRadius: 0
      },
      {
        label: 'Low Price',
        data: lowPrices,
        borderColor: 'rgb(76, 192, 132)',
        backgroundColor: 'rgba(76, 192, 43, 50.8)',
        borderDash: [5, 8],
        pointRadius: 0
      }
    ]
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `${symbol} Price History (Last ${displayDays} Days)`,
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

  return <Line data={data} options={options} />;
};

export default StockChart;