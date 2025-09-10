# real_time_alpha.py
import yfinance as yf
import pandas as pd
import numpy as np
import os
import time
import requests
import json
from datetime import datetime, timedelta
import warnings
from dotenv import load_dotenv
warnings.filterwarnings('ignore')

# Load environment variables from .env file
load_dotenv()

# Try to import statsmodels, but make it optional
try:
    import statsmodels.api as sm
    HAS_STATSMODELS = True
except ImportError:
    print("Warning: statsmodels not available. Market neutralization will be simplified.")
    HAS_STATSMODELS = False
    sm = None

# Alpha Vantage API configuration
ALPHA_VANTAGE_API_KEY = os.getenv('ALPHA_VANTAGE_API_KEY')
ALPHA_VANTAGE_BASE_URL = 'https://www.alphavantage.co/query'

if not ALPHA_VANTAGE_API_KEY:
    print("Warning: ALPHA_VANTAGE_API_KEY not found in .env file")
else:
    print(f"✓ Alpha Vantage API key loaded: {ALPHA_VANTAGE_API_KEY[:8]}...")

# ---- CONFIG ----
TICKERS = ['VTI','VOO','QQQ','NVDA','MSFT','AAPL','GOOGL','AMZN','JPM','XOM']
LOOKBACK_DAYS = 252  # days of historical data to maintain
HOLDING_PERIOD = 5  # business days
REFRESH_INTERVAL = 60  # seconds between real-time updates
DATA_DELAY_MAP = {'price':0, 'sentiment':0, 'fundamental':60, 'analyst':1, 'options':0, 'insider':5, 'short_interest':14}
TC = 0.0005
MAX_RETRIES = 2  # Reduced retries for faster fallback
RETRY_DELAY = 5  # seconds

# ---- ALPHA VANTAGE DATA FETCHING ----
def fetch_alpha_vantage_daily(symbol, api_key=ALPHA_VANTAGE_API_KEY):
    """Fetch daily stock data from Alpha Vantage API using free endpoint"""
    params = {
        'function': 'TIME_SERIES_DAILY',  # Free endpoint
        'symbol': symbol,
        'outputsize': 'full',  # Get full data (20+ years)
        'apikey': api_key
    }
    
    try:
        response = requests.get(ALPHA_VANTAGE_BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Check for API errors
        if 'Error Message' in data:
            raise ValueError(f"Alpha Vantage API Error: {data['Error Message']}")
        
        if 'Note' in data:
            raise ValueError(f"Alpha Vantage API Rate Limit: {data['Note']}")
            
        if 'Information' in data:
            raise ValueError(f"Alpha Vantage API Info: {data['Information']}")
        
        if 'Time Series (Daily)' not in data:
            raise ValueError(f"No daily data found for {symbol}")
        
        # Parse the time series data
        time_series = data['Time Series (Daily)']
        
        # Convert to DataFrame
        df_data = []
        for date_str, values in time_series.items():
            df_data.append({
                'Date': pd.to_datetime(date_str),
                'Open': float(values['1. open']),
                'High': float(values['2. high']),
                'Low': float(values['3. low']),
                'Close': float(values['4. close']),
                'Adj Close': float(values['4. close']),  # Use close as adj close for free tier
                'Volume': int(values['5. volume'])
            })
        
        df = pd.DataFrame(df_data)
        df.set_index('Date', inplace=True)
        df.sort_index(inplace=True)  # Sort by date ascending
        
        return df
        
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Network error fetching {symbol}: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON decode error for {symbol}: {e}")
    except Exception as e:
        raise ValueError(f"Unexpected error fetching {symbol}: {e}")

def fetch_alpha_vantage_intraday(symbol, interval='5min', api_key=ALPHA_VANTAGE_API_KEY):
    """Fetch intraday stock data from Alpha Vantage API"""
    params = {
        'function': 'TIME_SERIES_INTRADAY',
        'symbol': symbol,
        'interval': interval,
        'outputsize': 'full',
        'apikey': api_key
    }
    
    try:
        response = requests.get(ALPHA_VANTAGE_BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Check for API errors
        if 'Error Message' in data:
            raise ValueError(f"Alpha Vantage API Error: {data['Error Message']}")
        
        if 'Note' in data:
            raise ValueError(f"Alpha Vantage API Rate Limit: {data['Note']}")
        
        time_series_key = f'Time Series ({interval})'
        if time_series_key not in data:
            raise ValueError(f"No intraday data found for {symbol}")
        
        # Parse the time series data
        time_series = data[time_series_key]
        
        # Convert to DataFrame
        df_data = []
        for datetime_str, values in time_series.items():
            df_data.append({
                'DateTime': pd.to_datetime(datetime_str),
                'Open': float(values['1. open']),
                'High': float(values['2. high']),
                'Low': float(values['3. low']),
                'Close': float(values['4. close']),
                'Volume': int(values['5. volume'])
            })
        
        df = pd.DataFrame(df_data)
        df.set_index('DateTime', inplace=True)
        df.sort_index(inplace=True)
        
        # Add Adj Close (same as Close for intraday)
        df['Adj Close'] = df['Close']
        
        return df
        
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Network error fetching {symbol}: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON decode error for {symbol}: {e}")
    except Exception as e:
        raise ValueError(f"Unexpected error fetching {symbol}: {e}")
def generate_synthetic_data(tickers, lookback_days=252):
    """Generate synthetic market data as fallback"""
    print("Generating synthetic market data as fallback...")
    
    dates = pd.date_range(end=datetime.now().date(), periods=lookback_days, freq='B')
    panels = {}
    
    np.random.seed(42)  # For reproducible results
    
    for ticker in tickers:
        # Generate realistic price data using geometric Brownian motion
        base_price = 100.0
        returns = np.random.normal(0.0005, 0.02, lookback_days)  # Daily returns
        prices = [base_price]
        
        for ret in returns[1:]:
            prices.append(prices[-1] * (1 + ret))
        
        prices = np.array(prices)
        
        # Generate OHLC data
        daily_vol = np.random.uniform(0.005, 0.03, lookback_days)  # Daily volatility
        
        high = prices * (1 + daily_vol * np.random.uniform(0.3, 0.7, lookback_days))
        low = prices * (1 - daily_vol * np.random.uniform(0.3, 0.7, lookback_days))
        open_prices = prices * (1 + np.random.normal(0, 0.005, lookback_days))
        volume = np.random.uniform(1000000, 10000000, lookback_days)
        
        df = pd.DataFrame({
            'Open': open_prices,
            'High': high,
            'Low': low,
            'Close': prices,
            'Adj Close': prices,
            'Volume': volume
        }, index=dates)
        
        panels[ticker] = df
        print(f"✓ Generated synthetic data for {ticker}")
    
    # Create MultiIndex panel
    cols = pd.MultiIndex.from_product([tickers, ['Open','High','Low','Close','Adj Close','Volume']])
    panel = pd.DataFrame(index=dates, columns=cols)
    
    for ticker in tickers:
        for field in ['Open','High','Low','Close','Adj Close','Volume']:
            panel[(ticker, field)] = panels[ticker][field]
    
    return panel, tickers

def get_realtime_data(tickers, lookback_days=252, use_alpha_vantage=True):
    """Fetch real-time market data with Alpha Vantage API and fallback options"""
    print(f"Fetching real-time data for {len(tickers)} tickers...")
    
    panels = {}
    failed_tickers = []
    
    # Rate limiting for Alpha Vantage (5 calls per minute for free tier)
    api_delay = 12  # 12 seconds between calls to stay within rate limits
    
    for i, ticker in enumerate(tickers):
        for attempt in range(MAX_RETRIES):
            try:
                print(f"Fetching data for {ticker} (attempt {attempt + 1}/{MAX_RETRIES})...")
                
                if use_alpha_vantage and ALPHA_VANTAGE_API_KEY:
                    # Use Alpha Vantage API
                    df = fetch_alpha_vantage_daily(ticker)
                    
                    if df.empty:
                        raise ValueError(f'No data returned for {ticker} from Alpha Vantage')
                    
                    # Convert to business day frequency and forward fill
                    df = df.asfreq('B').ffill()
                    
                    # Keep only the most recent lookback_days
                    df = df.tail(lookback_days)
                    
                    panels[ticker] = df[['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']]
                    print(f"✓ Successfully fetched {len(df)} days of data for {ticker} from Alpha Vantage")
                    
                    # Rate limiting - wait between API calls
                    if i < len(tickers) - 1:  # Don't wait after the last ticker
                        print(f"  Waiting {api_delay} seconds for rate limiting...")
                        time.sleep(api_delay)
                    
                else:
                    # Fallback to yfinance
                    end_date = datetime.now()
                    start_date = end_date - timedelta(days=lookback_days * 1.5)
                    
                    df = yf.download(ticker, start=start_date, end=end_date, progress=False, interval='1d')
                    
                    if df.empty:
                        raise ValueError(f'No data returned for {ticker} from yfinance')
                    
                    # Ensure we have the required columns
                    required_cols = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
                    if not all(col in df.columns for col in required_cols):
                        raise ValueError(f'Missing required columns for {ticker}')
                    
                    # Convert to business day frequency and forward fill
                    df = df.asfreq('B').ffill()
                    panels[ticker] = df[required_cols].tail(lookback_days)
                    print(f"✓ Successfully fetched {len(df)} days of data for {ticker} from yfinance")
                
                break  # Success, break out of retry loop
                
            except Exception as e:
                print(f"⚠ Error fetching {ticker} (attempt {attempt + 1}): {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    failed_tickers.append(ticker)
                    print(f"✗ Failed to fetch data for {ticker} after {MAX_RETRIES} attempts")
    
    if failed_tickers:
        print(f"Warning: Failed to fetch data for {len(failed_tickers)} tickers: {failed_tickers}")
        # Remove failed tickers from the list
        tickers = [t for t in tickers if t not in failed_tickers]
    
    if not panels:
        print("\n⚠ All real-time data fetches failed. Switching to synthetic data...")
        return generate_synthetic_data(TICKERS, lookback_days)
    
    # Create MultiIndex panel
    cols = pd.MultiIndex.from_product([tickers, ['Open','High','Low','Close','Adj Close','Volume']])
    panel = pd.DataFrame(index=panels[tickers[0]].index, columns=cols)
    
    for ticker in tickers:
        for field in ['Open','High','Low','Close','Adj Close','Volume']:
            panel[(ticker, field)] = panels[ticker][field]
    
    # Keep only the most recent lookback_days of business days
    panel = panel.tail(lookback_days)
    
    return panel, tickers

# ---- FEATURE ENGINEERING ----
def parkinson_vol(high, low, window=20):
    """Calculate Parkinson volatility estimator with robust error handling"""
    try:
        # Use np.clip for robust handling of scalar vs Series inputs
        high_clipped = np.clip(high, 1e-10, np.inf)  # Avoid log(0)
        low_clipped = np.clip(low, 1e-10, np.inf)
        
        rs = (np.log(high_clipped / low_clipped))**2
        pv = rs.rolling(window).mean() / (4.0 * np.log(2))
        return np.sqrt(np.clip(pv, 0, np.inf)) * np.sqrt(252)
    except Exception as e:
        print(f"Warning in parkinson_vol calculation: {e}")
        return pd.Series(0.0, index=high.index) if hasattr(high, 'index') else 0.0

def calculate_features(panel, tickers):
    """Calculate technical indicators for all tickers"""
    print("Calculating technical features...")
    price_features = {}
    
    for ticker in tickers:
        try:
            close = panel[(ticker, 'Adj Close')]
            high = panel[(ticker, 'High')]
            low = panel[(ticker, 'Low')]
            
            # Skip if insufficient data
            if len(close.dropna()) < 30:
                print(f"Warning: Insufficient data for {ticker}, skipping...")
                continue
            
            ret = close.pct_change()
            
            price_features[ticker] = pd.DataFrame({
                'mom_5': close.pct_change(5),
                'mom_20': close.pct_change(20),
                'vol_20': ret.rolling(20).std(),
                'parkinson_vol_20': parkinson_vol(high, low, 20),
                'rsi': ret.rolling(14).mean() / (ret.rolling(14).std() + 1e-8),  # Add small epsilon
                'sma20': close.rolling(20).mean(),
                'boll_h': close.rolling(20).mean() + 2*ret.rolling(20).std(),
                'boll_l': close.rolling(20).mean() - 2*ret.rolling(20).std(),
            }, index=close.index)
            
        except Exception as e:
            print(f"Error calculating features for {ticker}: {e}")
            continue
    
    if not price_features:
        raise RuntimeError("Failed to calculate features for any tickers")
    
    return pd.concat(price_features, axis=1)

# ---- SENTIMENT ANALYSIS (Real-time placeholder) ----
def generate_sentiment_proxy(panel, tickers):
    """Generate sentiment proxy using price momentum and volatility"""
    print("Generating sentiment proxy...")
    dates = panel.index
    sentiment = pd.DataFrame(index=dates, columns=tickers)
    
    # Use price momentum and volatility as sentiment proxy
    for ticker in tickers:
        try:
            if (ticker, 'Adj Close') not in panel.columns:
                continue
                
            close = panel[(ticker, 'Adj Close')]
            ret = close.pct_change()
            
            # Sentiment proxy: combination of short-term momentum and volatility regime
            mom_3 = close.pct_change(3)
            vol_5 = ret.rolling(5).std()
            vol_20 = ret.rolling(20).std()
            
            # Normalize and combine
            mom_norm = (mom_3 - mom_3.rolling(20).mean()) / (mom_3.rolling(20).std() + 1e-8)
            vol_regime = (vol_5 - vol_20) / (vol_20 + 1e-8)  # Low vol regime = positive sentiment
            
            sentiment[ticker] = 0.6 * mom_norm - 0.4 * vol_regime
            
        except Exception as e:
            print(f"Error generating sentiment for {ticker}: {e}")
            sentiment[ticker] = 0.0
    
    # Create sentiment DataFrame with proper column naming
    sent_data = {}
    for t in tickers:
        if t in sentiment.columns:
            sent_data[(t, 'sentiment')] = sentiment[t]
    
    return pd.DataFrame(sent_data, index=sentiment.index)

# ---- SIGNAL GENERATION ----
def generate_signals(price_features_panel, sent_panel, tickers):
    """Generate trading signals with data delay handling"""
    print("Generating trading signals...")
    
    # Combine features
    combined = pd.concat([price_features_panel, sent_panel], axis=1)
    
    # Map feature -> category for delay management
    feature_to_cat = {}
    for t in tickers:
        for feat in ['mom_5','mom_20','vol_20','parkinson_vol_20','rsi','sma20','boll_h','boll_l']:
            if (t, feat) in combined.columns:
                feature_to_cat[(t, feat)] = 'price'
        if (t, 'sentiment') in combined.columns:
            feature_to_cat[(t, 'sentiment')] = 'sentiment'
    
    # Apply data delay (shift per category)
    combined_lagged = combined.copy()
    for col in combined.columns:
        t, feat = col
        cat = feature_to_cat.get((t, feat), 'price')
        d = DATA_DELAY_MAP.get(cat, 0)
        if d > 0:
            combined_lagged[col] = combined_lagged[col].shift(d)
    
    # Construct combined signal per ticker
    signal = pd.DataFrame(index=combined.index, columns=tickers)
    
    for t in tickers:
        try:
            # Check if all required features exist
            required_features = [(t, 'mom_5'), (t, 'mom_20'), (t, 'sentiment'), (t, 'parkinson_vol_20')]
            missing_features = [f for f in required_features if f not in combined_lagged.columns]
            
            if missing_features:
                print(f"Warning: Missing features for {t}: {missing_features}")
                signal[t] = 0.0
                continue
            
            # Combine signals with proper error handling
            mom_5 = combined_lagged[(t, 'mom_5')].fillna(0)
            mom_20 = combined_lagged[(t, 'mom_20')].fillna(0)
            sentiment = combined_lagged[(t, 'sentiment')].fillna(0)
            park_vol = combined_lagged[(t, 'parkinson_vol_20')].fillna(1)
            
            # Avoid division by zero in volatility term
            vol_term = np.where(park_vol > 0, 1 / park_vol, 0) * 0.2
            
            s = (mom_5 * 0.35 + 
                 mom_20 * 0.15 + 
                 sentiment * 0.3 + 
                 vol_term)
            
            # Time series z-score normalization
            s_mean = s.rolling(60, min_periods=20).mean()
            s_std = s.rolling(60, min_periods=20).std()
            signal[t] = (s - s_mean) / (s_std + 1e-8)  # Add small epsilon to avoid division by zero
            
        except Exception as e:
            print(f"Error generating signal for {t}: {e}")
            signal[t] = 0.0
    
    return signal

# ---- PORTFOLIO CONSTRUCTION ----
def calculate_portfolio_weights(signal, tickers, holding_period=5):
    """Calculate portfolio weights with ranking and neutralization"""
    print("Calculating portfolio weights...")
    
    # Apply minimum 1-day signal delay
    signal_lagged = signal.shift(1)
    
    # Rebalance dates
    rebalance_dates = signal_lagged.index[::holding_period]
    signal_reb = signal_lagged.reindex(rebalance_dates).ffill()
    
    # Ranking and weight assignment
    ranks = signal_reb.rank(axis=1, pct=True)
    top_q = 0.2
    bottom_q = 0.2
    
    weights = pd.DataFrame(0.0, index=signal_reb.index, columns=tickers)
    
    for d in signal_reb.index:
        try:
            row = ranks.loc[d].dropna()  # Remove any NaN ranks
            
            if len(row) == 0:
                continue
                
            longs = row >= (1 - top_q)
            shorts = row <= bottom_q
            
            if longs.sum() > 0:
                weights.loc[d, longs.index[longs]] = 1.0 / longs.sum()
            if shorts.sum() > 0:
                weights.loc[d, shorts.index[shorts]] = -1.0 / shorts.sum()
            
            # Normalize to unit gross exposure
            gross = weights.loc[d].abs().sum()
            if gross > 0:
                weights.loc[d] = weights.loc[d] / gross
                
        except Exception as e:
            print(f"Error calculating weights for {d}: {e}")
            continue
    
    return weights, rebalance_dates

# ---- MARKET NEUTRALIZATION ----
def neutralize_portfolio(weights, panel, tickers, rebalance_dates):
    """Apply market beta neutralization to portfolio weights"""
    print("Applying market neutralization...")
    
    try:
        # Download market benchmark (VTI)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=500)  # Need enough history for beta calculation
        
        market_data = yf.download('VTI', start=start_date, end=end_date, progress=False)
        if market_data.empty:
            print("Warning: Could not fetch market data, skipping neutralization")
            return weights
            
        market = market_data['Adj Close'].asfreq('B').ffill().pct_change().reindex(rebalance_dates).ffill()
        
        # Calculate adjusted close prices and returns
        adj_close = pd.concat([panel[(t, 'Adj Close')].rename(t) for t in tickers 
                              if (t, 'Adj Close') in panel.columns], axis=1)
        returns = adj_close.pct_change().reindex(rebalance_dates).ffill()
        
        # Calculate betas
        betas = {}
        for t in tickers:
            try:
                if t not in returns.columns:
                    betas[t] = 0.0
                    continue
                    
                df = pd.concat([returns[t], market], axis=1).dropna()
                if df.shape[0] > 20 and HAS_STATSMODELS:
                    # Use statsmodels for robust regression
                    X = sm.add_constant(df.iloc[:, 1])
                    ols = sm.OLS(df.iloc[:, 0], X).fit()
                    betas[t] = ols.params[1] if len(ols.params) > 1 else 0.0
                elif df.shape[0] > 20:
                    # Simple correlation-based beta calculation as fallback
                    corr_matrix = df.corr()
                    if len(corr_matrix) >= 2:
                        vol_ratio = df.iloc[:, 0].std() / (df.iloc[:, 1].std() + 1e-8)
                        betas[t] = corr_matrix.iloc[0, 1] * vol_ratio
                    else:
                        betas[t] = 0.0
                else:
                    betas[t] = 0.0
            except Exception as e:
                print(f"Error calculating beta for {t}: {e}")
                betas[t] = 0.0
        
        beta_series = pd.Series(betas)
        
        # Apply neutralization
        w = weights.copy()
        for d in w.index:
            try:
                wd = w.loc[d]
                port_beta = (wd * beta_series).sum()
                
                # Neutralization adjustment
                beta_sum = beta_series.abs().sum()
                if beta_sum > 1e-9:
                    adj = port_beta * beta_series / beta_sum
                    w.loc[d] = wd - adj
                    
                    # Renormalize
                    gross = w.loc[d].abs().sum()
                    if gross > 0:
                        w.loc[d] = w.loc[d] / gross
            except Exception as e:
                print(f"Error neutralizing weights for {d}: {e}")
                continue
        
        return w
        
    except Exception as e:
        print(f"Error in market neutralization: {e}")
        return weights

# ---- BACKTESTING AND METRICS ----
def calculate_performance_metrics(weights, panel, tickers, rebalance_dates, holding_period):
    """Calculate portfolio performance metrics"""
    print("Calculating performance metrics...")
    
    try:
        # Calculate adjusted close prices
        adj_close = pd.concat([panel[(t, 'Adj Close')].rename(t) for t in tickers 
                              if (t, 'Adj Close') in panel.columns], axis=1)
        
        # Calculate period returns between rebalance dates
        period_rets = []
        period_dates = []
        
        for i in range(len(rebalance_dates) - 1):
            t0 = rebalance_dates[i]
            t1 = rebalance_dates[i + 1]
            
            try:
                p0 = adj_close.loc[t0]
                p1 = adj_close.loc[t1]
                r = (p1 - p0) / p0
                period_rets.append(r)
                period_dates.append(t0)
            except KeyError:
                continue
        
        if not period_rets:
            print("Warning: No valid period returns calculated")
            return None, None, {}
        
        period_rets = pd.DataFrame(period_rets, index=pd.Index(period_dates), columns=adj_close.columns)
        
        # Calculate portfolio returns
        port_rets = []
        turnovers = []
        prev_w = pd.Series(0.0, index=tickers)
        
        for d in period_rets.index:
            try:
                wd = weights.loc[d].reindex(tickers).fillna(0)
                period_ret = period_rets.loc[d].reindex(tickers).fillna(0)
                
                ret = (wd * period_ret).sum()
                port_rets.append(ret)
                
                turnover = (wd - prev_w).abs().sum()
                turnovers.append(turnover)
                
                prev_w = wd.copy()
            except Exception as e:
                print(f"Error calculating return for {d}: {e}")
                continue
        
        if not port_rets:
            print("Warning: No portfolio returns calculated")
            return None, None, {}
        
        port_rets = pd.Series(port_rets, index=period_rets.index)
        
        # Calculate metrics
        periods_per_year = 252 / holding_period
        ann_return = port_rets.mean() * periods_per_year
        ann_vol = port_rets.std() * np.sqrt(periods_per_year)
        sharpe = ann_return / ann_vol if ann_vol > 0 else np.nan
        
        cum = (1 + port_rets).cumprod()
        peak = cum.cummax()
        drawdown = (cum - peak) / peak
        max_dd = drawdown.min()
        
        avg_turnover = np.mean(turnovers) if turnovers else 0.0
        
        metrics = {
            'sharpe': sharpe,
            'ann_return': ann_return,
            'ann_vol': ann_vol,
            'max_drawdown': max_dd,
            'avg_turnover': avg_turnover,
            'total_periods': len(port_rets)
        }
        
        return port_rets, turnovers, metrics
        
    except Exception as e:
        print(f"Error in performance calculation: {e}")
        return None, None, {}

# ---- REAL-TIME EXECUTION ENGINE ----
def save_results(weights, port_rets, signal, metrics, timestamp):
    """Save results with timestamp"""
    try:
        os.makedirs('artifacts', exist_ok=True)
        
        # Save with timestamp
        ts_str = timestamp.strftime('%Y%m%d_%H%M%S')
        
        if weights is not None:
            weights.to_csv(f'artifacts/weights_{ts_str}.csv')
            # Also save as latest
            weights.to_csv('artifacts/weights_latest.csv')
        
        if port_rets is not None:
            port_rets.to_csv(f'artifacts/portfolio_returns_{ts_str}.csv')
            port_rets.to_csv('artifacts/portfolio_returns_latest.csv')
        
        if signal is not None:
            signal.to_csv(f'artifacts/signals_{ts_str}.csv')
            signal.to_csv('artifacts/signals_latest.csv')
        
        # Save metrics
        if metrics:
            metrics_df = pd.Series(metrics)
            metrics_df.to_csv(f'artifacts/metrics_{ts_str}.csv')
            metrics_df.to_csv('artifacts/metrics_latest.csv')
        
        print(f"✓ Results saved with timestamp {ts_str}")
        
    except Exception as e:
        print(f"Error saving results: {e}")

def run_realtime_alpha():
    """Main real-time alpha execution function"""
    print("\n" + "="*60)
    print("REAL-TIME ALPHA STRATEGY EXECUTION")
    print("="*60)
    
    iteration = 0
    
    while True:
        try:
            iteration += 1
            timestamp = datetime.now()
            print(f"\n[Iteration {iteration}] Starting at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # 1. Fetch real-time data
            print("\n1. Fetching real-time market data...")
            panel, active_tickers = get_realtime_data(TICKERS, LOOKBACK_DAYS)
            print(f"✓ Successfully fetched data for {len(active_tickers)} tickers")
            
            # 2. Calculate features
            print("\n2. Calculating technical features...")
            price_features_panel = calculate_features(panel, active_tickers)
            
            # 3. Generate sentiment proxy
            print("\n3. Generating sentiment signals...")
            sent_panel = generate_sentiment_proxy(panel, active_tickers)
            
            # 4. Generate trading signals
            print("\n4. Generating trading signals...")
            signal = generate_signals(price_features_panel, sent_panel, active_tickers)
            
            # 5. Calculate portfolio weights
            print("\n5. Calculating portfolio weights...")
            weights, rebalance_dates = calculate_portfolio_weights(signal, active_tickers, HOLDING_PERIOD)
            
            # 6. Apply market neutralization
            print("\n6. Applying market neutralization...")
            weights_neutral = neutralize_portfolio(weights, panel, active_tickers, rebalance_dates)
            
            # 7. Calculate performance metrics
            print("\n7. Calculating performance metrics...")
            port_rets, turnovers, metrics = calculate_performance_metrics(
                weights_neutral, panel, active_tickers, rebalance_dates, HOLDING_PERIOD
            )
            
            # 8. Display results
            print("\n" + "="*40)
            print("CURRENT PORTFOLIO METRICS")
            print("="*40)
            
            if metrics:
                for key, value in metrics.items():
                    if isinstance(value, float):
                        print(f"{key.replace('_', ' ').title()}: {value:.4f}")
                    else:
                        print(f"{key.replace('_', ' ').title()}: {value}")
            
            # Show current positions
            if weights_neutral is not None and len(weights_neutral) > 0:
                latest_weights = weights_neutral.iloc[-1]
                non_zero_weights = latest_weights[latest_weights.abs() > 0.001]
                
                if len(non_zero_weights) > 0:
                    print("\nCurrent Positions:")
                    for ticker, weight in non_zero_weights.sort_values(ascending=False).items():
                        print(f"  {ticker}: {weight:+.3f}")
                else:
                    print("\nNo active positions")
            
            # 9. Save results
            print("\n8. Saving results...")
            save_results(weights_neutral, port_rets, signal, metrics, timestamp)
            
            print(f"\n✓ Iteration {iteration} completed successfully at {datetime.now().strftime('%H:%M:%S')}")
            print(f"Next update in {REFRESH_INTERVAL} seconds...")
            
            # Wait for next iteration
            time.sleep(REFRESH_INTERVAL)
            
        except KeyboardInterrupt:
            print("\n\n⚠ Real-time execution stopped by user")
            break
            
        except Exception as e:
            print(f"\n❌ Error in iteration {iteration}: {e}")
            print(f"Retrying in {REFRESH_INTERVAL} seconds...")
            time.sleep(REFRESH_INTERVAL)
            continue

def run_single_execution():
    """Run a single execution (for testing or one-time analysis)"""
    print("\n" + "="*60)
    print("SINGLE ALPHA STRATEGY EXECUTION")
    print("="*60)
    
    try:
        timestamp = datetime.now()
        print(f"Starting execution at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Execute the pipeline once
        panel, active_tickers = get_realtime_data(TICKERS, LOOKBACK_DAYS)
        price_features_panel = calculate_features(panel, active_tickers)
        sent_panel = generate_sentiment_proxy(panel, active_tickers)
        signal = generate_signals(price_features_panel, sent_panel, active_tickers)
        weights, rebalance_dates = calculate_portfolio_weights(signal, active_tickers, HOLDING_PERIOD)
        weights_neutral = neutralize_portfolio(weights, panel, active_tickers, rebalance_dates)
        port_rets, turnovers, metrics = calculate_performance_metrics(
            weights_neutral, panel, active_tickers, rebalance_dates, HOLDING_PERIOD
        )
        
        # Display and save results
        print("\n" + "="*40)
        print("PORTFOLIO METRICS")
        print("="*40)
        
        if metrics:
            for key, value in metrics.items():
                if isinstance(value, float):
                    print(f"{key.replace('_', ' ').title()}: {value:.4f}")
                else:
                    print(f"{key.replace('_', ' ').title()}: {value}")
        
        save_results(weights_neutral, port_rets, signal, metrics, timestamp)
        print("\n✓ Execution completed successfully")
        
        return weights_neutral, port_rets, signal, metrics
        
    except Exception as e:
        print(f"❌ Error in execution: {e}")
        return None, None, None, None

if __name__ == "__main__":
    import sys
    
    print("Real-Time Alpha Strategy")
    print("Choose execution mode:")
    print("1. Single execution (default)")
    print("2. Continuous real-time execution")
    
    try:
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == '2':
            print("\nStarting continuous real-time execution...")
            print("Press Ctrl+C to stop")
            run_realtime_alpha()
        else:
            print("\nRunning single execution...")
            run_single_execution()
            
    except KeyboardInterrupt:
        print("\n\nExecution stopped by user")
    except Exception as e:
        print(f"\nError: {e}")
