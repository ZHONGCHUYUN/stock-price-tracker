from pathlib import Path
import pandas as pd
import yfinance as yf

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)


def fetch(ticker: str, start: str, end: str | None = None, cache: bool = True) -> pd.DataFrame:
    """Fetch OHLCV via yfinance; normalize columns; optional parquet cache."""
    end_key = end or "latest"
    cache_path = CACHE_DIR / f"{ticker}_{start}_{end_key}.parquet"
    if cache and cache_path.exists():
        try:
            return pd.read_parquet(cache_path)
        except Exception:
            # If a parquet engine (pyarrow/fastparquet) is not installed, skip cache read
            pass

    df = yf.download(ticker, start=start, end=end, group_by="ticker", auto_adjust=False)
    if df.empty:
        raise ValueError(f"No data for {ticker} in range {start}..{end}")

    df.reset_index(inplace=True)

    # Flatten MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = ["_".join(c).strip() if c[1] else c[0] for c in df.columns]

    # Normalize to canonical column names
    for col in ["Open", "High", "Low", "Close", "Adj Close", "Volume"]:
        prefixed = f"{ticker}_{col}"
        if prefixed in df.columns:
            df.rename(columns={prefixed: col}, inplace=True)

    if cache:
        try:
            df.to_parquet(cache_path)
        except Exception:
            # If no parquet engine is available, skip cache write
            pass
    return df
