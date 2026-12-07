"""Stock data, returns, and rolling volatility."""
from pathlib import Path

import pandas as pd

TICKER = "AAPL"
START = "2021-01-01"
END = "2026-11-01"
CACHE = Path(__file__).resolve().parent.parent / "data" / "aapl_close.csv"


def download():
    """Fetch daily closing prices with yfinance."""
    import yfinance as yf
    data = yf.download(TICKER, start=START, end=END, auto_adjust=False, progress=False)
    close = data["Close"].squeeze().dropna().rename("Close")
    if close.empty:
        raise RuntimeError("yfinance returned no data")
    return close


def load_close(refresh=False):
    """Read the cached prices, or fetch them when asked or when no cache exists."""
    if refresh or not CACHE.exists():
        try:
            close = download()
            CACHE.parent.mkdir(exist_ok=True)
            close.to_csv(CACHE)
            return close
        except Exception as error:
            if not CACHE.exists():
                raise
            print(f"Download failed ({error}). The cached prices are used.")
    return pd.read_csv(CACHE, index_col=0, parse_dates=True)["Close"]


def daily_returns(close):
    """R_t = (P_t - P_(t-1)) / P_(t-1)."""
    return close.pct_change()


def rolling_volatility(returns, window=10):
    """Standard deviation of the daily returns over a rolling window."""
    return returns.rolling(window).std()
