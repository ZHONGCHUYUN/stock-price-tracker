

from data import fetch
from indicators import ema, rsi_wilder, macd
import pandas as pd

def screen(tickers, start, end=None):
    rows = []
    for t in tickers:
        df = fetch(t, start, end, cache=True)
        df["EMA12"] = ema(df["Close"], 12)
        df["EMA26"] = ema(df["Close"], 26)
        df["RSI"] = rsi_wilder(df["Close"], 14)
        m, s, h = macd(df["Close"])
        df["MACD"], df["MACD_SIGNAL"], df["MACD_HIST"] = m, s, h
        rows.append({
            "Ticker": t,
            "TrendUp": bool(df["EMA12"].iloc[-1] > df["EMA26"].iloc[-1]),
            "RSI": float(df["RSI"].iloc[-1]),
            "MACD_HIST": float(df["MACD_HIST"].iloc[-1]),
            "Close": float(df["Close"].iloc[-1]),
        })
    return pd.DataFrame(rows).sort_values(by=["TrendUp", "MACD_HIST", "RSI"], ascending=[False, False, True])