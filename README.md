# Real-Time Alpha Strategy

A quantitative trading strategy that generates alpha signals using real-time market data from Alpha Vantage API. The strategy combines technical indicators, sentiment proxies, and market neutralization to create a long/short equity portfolio.

## 🚀 Features

- **Real-time Data**: Fetches live market data using Alpha Vantage API
- **Technical Indicators**: Momentum, volatility, Parkinson volatility, RSI, Bollinger Bands
- **Sentiment Analysis**: Price-based sentiment proxy using momentum and volatility regimes
- **Market Neutral**: Beta-neutral portfolio construction
- **Risk Management**: Robust error handling with synthetic data fallback
- **Performance Analytics**: Comprehensive metrics including Sharpe ratio, drawdown, turnover
- **Rate Limiting**: Respects API constraints with automatic delays
- **Real-time Monitoring**: Continuous execution mode for live trading signals

## 📋 Requirements

### Python Dependencies

```bash
pip install pandas numpy yfinance requests python-dotenv
```

### Optional Dependencies

```bash
pip install statsmodels  # For advanced market neutralization
```

### API Key

- Free Alpha Vantage API key from [alphavantage.co](https://www.alphavantage.co/support/#api-key)
- 5 API calls per minute, 500 per day (free tier)

## ⚙️ Setup

1. **Clone or download the project files**

2. **Create environment file**

   ```bash
   # Create .env file in project directory
   echo "ALPHA_VANTAGE_API_KEY=YOUR_API_KEY_HERE" > .env
   ```

3. **Install dependencies**

   ```bash
   pip install pandas numpy yfinance requests python-dotenv
   ```

4. **Run the strategy**

   ```bash
   python alpha.py
   ```

## 🎯 Strategy Overview

### Data Sources

- **Primary**: Alpha Vantage API (real-time stock data)
- **Fallback**: yfinance (Yahoo Finance)

### Results

```

========================================
PORTFOLIO METRICS
========================================
Sharpe: -0.9538
Ann Return: -0.1087
Ann Vol: 0.1139
Max Drawdown: -0.1809
Avg Turnover: 1.1767
Total Periods: 50

```
