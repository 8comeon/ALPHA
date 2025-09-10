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

## 🏗️ Project Structure

```
├── alpha.py                 # Main strategy implementation
├── alpha_test.py           # Synthetic data testing
├── test_alpha_vantage.py   # Alpha Vantage API testing
├── .env                    # API key configuration
├── artifacts/              # Generated output files
│   ├── weights_latest.csv
│   ├── portfolio_returns_latest.csv
│   ├── signals_latest.csv
│   └── metrics_latest.csv
└── README.md              # This file
```

## 🎯 Strategy Overview

### Data Sources

- **Primary**: Alpha Vantage API (real-time stock data)
- **Fallback**: yfinance (Yahoo Finance)
- **Emergency**: Synthetic data generation

### Universe

Default tickers: VTI, VOO, QQQ, NVDA, MSFT, AAPL, GOOGL, AMZN, JPM, XOM

### Signal Generation

1. **Technical Features**:
   - 5-day and 20-day momentum
   - 20-day rolling volatility
   - Parkinson volatility estimator
   - RSI (14-period)
   - Bollinger Bands

2. **Sentiment Proxy**:
   - Short-term momentum signals
   - Volatility regime indicators
   - Combined momentum-volatility score

3. **Combined Alpha**:
   - 35% momentum (5-day)
   - 15% momentum (20-day)
   - 30% sentiment proxy
   - 20% inverse volatility

### Portfolio Construction

- **Long**: Top 20% ranked stocks
- **Short**: Bottom 20% ranked stocks
- **Rebalancing**: Every 5 business days
- **Market Neutral**: Beta-hedged portfolio
- **Position Sizing**: Equal-weighted within long/short buckets

## 📊 Usage

### Single Execution

```bash
python alpha.py
# Choose option 1 for single execution
```

### Continuous Monitoring

```bash
python alpha.py
# Choose option 2 for real-time execution
# Press Ctrl+C to stop
```

### Test API Connection

```bash
python test_alpha_vantage.py
```

## 📈 Performance Metrics

The strategy calculates comprehensive performance metrics:

- **Sharpe Ratio**: Risk-adjusted returns
- **Annual Return**: Annualized portfolio returns
- **Annual Volatility**: Portfolio volatility
- **Maximum Drawdown**: Worst peak-to-trough decline
- **Average Turnover**: Portfolio turnover rate
- **Total Periods**: Number of rebalancing periods

## 📁 Output Files

All results are saved in the `artifacts/` directory:

### Latest Results

- `weights_latest.csv` - Current portfolio weights
- `portfolio_returns_latest.csv` - Portfolio return history
- `signals_latest.csv` - Trading signals for all tickers
- `metrics_latest.csv` - Performance metrics summary

### Timestamped Results

- `weights_YYYYMMDD_HHMMSS.csv`
- `portfolio_returns_YYYYMMDD_HHMMSS.csv`
- `signals_YYYYMMDD_HHMMSS.csv`
- `metrics_YYYYMMDD_HHMMSS.csv`

## ⚠️ Important Notes

### Rate Limiting

- Alpha Vantage free tier: 5 calls per minute
- Automatic 12-second delays between API calls
- Full data fetch takes ~2 minutes for 10 tickers

### Data Limitations

- Uses `TIME_SERIES_DAILY` (free endpoint)
- Adjusted close prices not available on free tier
- Falls back to close price as proxy

### Risk Considerations

- Strategy is for educational/research purposes
- Past performance doesn't guarantee future results
- Consider transaction costs in live implementation
- Monitor API usage limits

## 🔧 Configuration

### Modifying Strategy Parameters

Edit the configuration section in `alpha.py`:

```python
# ---- CONFIG ----
TICKERS = ['VTI','VOO','QQQ','NVDA','MSFT','AAPL','GOOGL','AMZN','JPM','XOM']
LOOKBACK_DAYS = 252          # Historical data window
HOLDING_PERIOD = 5           # Rebalancing frequency (days)
REFRESH_INTERVAL = 60        # Real-time update interval (seconds)
MAX_RETRIES = 2              # API retry attempts
RETRY_DELAY = 2              # Delay between retries (seconds)
```

### Signal Weights

Modify signal combination weights in the `generate_signals()` function:

```python
s = (mom_5 * 0.35 +          # 5-day momentum weight
     mom_20 * 0.15 +         # 20-day momentum weight  
     sentiment * 0.3 +       # Sentiment weight
     vol_term)               # Volatility term weight
```

### Portfolio Parameters

Adjust ranking thresholds in `calculate_portfolio_weights()`:

```python
top_q = 0.2      # Top quintile for long positions
bottom_q = 0.2   # Bottom quintile for short positions
```

## 🛠️ Troubleshooting

### Common Issues

1. **API Key Not Found**

   ```
   Warning: ALPHA_VANTAGE_API_KEY not found in .env file
   ```

   - Ensure `.env` file exists in project directory
   - Check API key format: `ALPHA_VANTAGE_API_KEY=YOUR_KEY`

2. **Rate Limiting**

   ```
   Alpha Vantage API Rate Limit: Thank you for using Alpha Vantage!
   ```

   - Wait 1 minute before retrying
   - Consider upgrading to premium tier for higher limits

3. **Network Issues**
   - Strategy automatically falls back to yfinance
   - If both fail, synthetic data is generated

4. **Import Errors**
   - Install missing packages: `pip install package_name`
   - python-dotenv is required for `.env` file loading

### Performance Issues

- **Negative Sharpe Ratio**: Consider adjusting signal weights or lookback periods
- **High Turnover**: Increase holding period or add transaction cost penalties
- **Large Drawdowns**: Implement additional risk controls or position sizing

## 📚 Algorithm Details

### Parkinson Volatility

```python
rs = (log(High/Low))^2
parkinson_vol = sqrt(mean(rs) / (4 * log(2))) * sqrt(252)
```

### Z-Score Normalization

```python
signal = (raw_signal - rolling_mean(60)) / rolling_std(60)
```

### Market Neutralization

```python
portfolio_beta = sum(weight_i * beta_i)
adjusted_weights = weights - portfolio_beta * betas / sum(abs(betas))
```

## 📄 License

This project is for educational and research purposes. Use at your own risk.

## 🤝 Contributing

Feel free to fork, modify, and improve the strategy. Suggested enhancements:

- Additional technical indicators
- Machine learning signal generation
- Alternative data sources
- Advanced risk management
- Portfolio optimization techniques

---

**Disclaimer**: This is a research/educational tool. Not financial advice. Always do your own research before making investment decisions.
