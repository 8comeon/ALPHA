# ALPHA-1: Professional Quantitative Trading Strategy

**A comprehensive, professional-grade quantitative trading system with CVXPY optimization and advanced performance analysis.**

## 🎯 Project Overview

ALPHA-1 is a sophisticated quantitative trading strategy that combines:

- **Real-time market data** from multiple sources (Alpha Vantage, yfinance)
- **Professional portfolio optimization** using CVXPY with transaction cost modeling
- **Comprehensive performance analysis** including Sharpe ratio, Information Coefficient, and tracking error
- **Strategy comparison framework** for before/after analysis
- **Clean modular architecture** following professional development standards

## 🚀 Key Features

### Professional Portfolio Optimization

- **CVXPY-based optimization** with convex optimization methods
- **Transaction cost modeling** with gamma parameter
- **Risk-return trade-off management** using lambda parameter
- **Constraint handling** (position limits, market neutrality)

### Comprehensive Performance Analysis

- **Sharpe Ratio** tracking and comparison
- **Information Ratio** and tracking error analysis
- **Information Coefficient (IC)** for predictive power validation
- **Drawdown analysis** and risk metrics
- **Turnover analysis** for transaction cost assessment

### Strategy Comparison Framework

- **Before/after analysis** for strategy modifications
- **Multi-metric comparison** (Sharpe, IC, turnover, diversification)
- **Predictive power validation** through IC analysis
- **Visual performance comparison** with comprehensive charts

## 📊 Technology Stack

- **Python 3.8+**
- **Core Libraries**: pandas, numpy, cvxpy
- **Data Sources**: Alpha Vantage API (primary), synthetic data (fallback)
- **Visualization**: matplotlib
- **Optimization**: CVXPY with ECOS solver
- **Environment Management**: python-dotenv

## 🛠 Installation & Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd ALPHA-1
   ```

2. **Install dependencies**

   ```bash
   pip install pandas numpy cvxpy yfinance requests matplotlib python-dotenv
   ```

3. **Set up API key** (optional for Alpha Vantage)

   ```bash
   echo "ALPHA_VANTAGE_API_KEY=your_key_here" > .env
   ```

## 🎮 Usage

Run the main strategy:

```bash
python alpha.py
```

**Choose from 3 execution modes:**

1. **Full backtest with charts** - Complete analysis with visualizations
2. **Strategy comparison analysis** - Compare different strategy variants
3. **Quick performance summary** - Fast performance overview

## 📈 Strategy Components

### Signal Generation

- **Momentum signals** (5-day, 20-day)
- **Mean reversion** indicators
- **Volatility regime** detection
- **Cross-sectional normalization**

### Portfolio Construction

- **Mean-variance optimization** with CVXPY
- **Transaction cost penalties** (L1 norm)
- **Position limits** (max 10% per asset)
- **Market neutrality** constraints

### Performance Metrics

- **Risk-adjusted returns** (Sharpe ratio)
- **Information metrics** (IC, Information Ratio)
- **Risk metrics** (max drawdown, volatility)
- **Efficiency metrics** (turnover, tracking error)

## 🔍 Strategy Comparison Analysis

The framework provides comprehensive before/after comparison:

### Key Metrics Compared

1. **Sharpe Ratio Before vs After** - Risk-adjusted return changes
2. **Turnover (per period)** - Transaction cost implications  
3. **Diversification Ratio** - Portfolio variance vs average asset variance
4. **Information Coefficient (IC)** - Predictive power validation

### Strategic Insights

- **Predictive Power Validation**: IC analysis confirms genuine alpha
- **Risk Management Trade-offs**: Quantified impact of constraints
- **Cost-Benefit Analysis**: Turnover vs performance improvements
- **Implementation Guidance**: Data-driven strategy optimization

## 📁 Project Structure

```
ALPHA-1/
├── alpha.py                           # Main strategy implementation
├── Strategy_Comparison_Analysis.md     # Detailed analysis documentation
├── README.md                          # Project documentation
├── .env                              # Environment variables
└── artifacts/                        # Generated results and analysis
```

## 🎯 Performance Characteristics

- **Professional-grade optimization** using CVXPY
- **Transaction cost awareness** in portfolio construction
- **Risk management** through position limits and constraints
- **Predictive power validation** via Information Coefficient analysis
- **Comprehensive metrics** for institutional-quality analysis

## 🔧 Configuration

### Key Parameters

- `LAMBDA_RISK_AVERSION = 5.0` - Risk aversion parameter
- `GAMMA_TRANSACTION_COST = 0.01` - Transaction cost penalty
- `REBALANCE_FREQUENCY = 5` - Days between rebalancing
- `LOOKBACK_DAYS = 252` - Historical data window

### Constraints

- **Position limits**: ±10% per asset
- **Full investment**: Sum of weights = 1
- **Transaction cost minimization**: L1 penalty on weight changes

## 🚨 Professional Standards

- **Clean architecture** with focused modules
- **Clear data flow**: Fetch → Optimize → Backtest → Analyze
- **Professional library usage**: CVXPY, pandas, numpy
- **Comprehensive error handling** and fallback mechanisms
- **Institutional-quality metrics** and analysis

---

**ALPHA-1** - Professional quantitative trading for the modern era.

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





Fetches historical and intraday price data for a universe of tickers (Alpha Vantage primary, yfinance or synthetic fallback).

Engineers technical features (momentum, volatility, Parkinson vol, RSI, SMA, Bollinger bands) and builds a simple sentiment proxy from short-term momentum & volatility.

Combines features (with configurable data-delay handling) to produce time-series trading signals per ticker.

Ranks signals, assigns long/short portfolio weights on a periodic rebalance (holding period), then market-neutralizes those weights using beta estimates.

Backtests the strategy over rebalance periods to compute metrics (annualized return, vol, Sharpe, max drawdown, turnover) and saves results/artifacts.

Can run once for testing or loop continuously as a real-time execution engine that updates and persists outputs.
```
