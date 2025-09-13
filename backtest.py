

import numpy as np
import pandas as pd

def backtest_long_only(df: pd.DataFrame, signal: pd.Series, fee_bps: float = 5.0):
    """Vectorized long-only backtest. fee_bps applied on position changes."""
    price = df["Close"].astype(float)
    # Keep last known position until it changes
    pos = signal.astype(int).replace(to_replace=0, method="ffill").fillna(0)
    ret = price.pct_change().fillna(0)
    raw = pos.shift(1).fillna(0) * ret
    trades = pos.diff().fillna(0).abs()
    cost = trades * (fee_bps / 10000.0)
    equity = (1 + raw - cost).cumprod()

    if len(equity) == 0:
        stats = {"CAGR": 0.0, "Vol_Ann": 0.0, "Sharpe": 0.0, "MaxDD": 0.0, "Trades": 0}
        return equity, pd.Series(stats)

    cagr = equity.iloc[-1] ** (252 / max(1, len(equity))) - 1
    vol_ann = raw.std() * np.sqrt(252)
    sharpe = (raw.mean() / (vol_ann + 1e-12)) * np.sqrt(252)
    maxdd = ((equity / equity.cummax()) - 1).min()
    stats = {"CAGR": cagr, "Vol_Ann": vol_ann, "Sharpe": sharpe, "MaxDD": maxdd, "Trades": int(trades.sum())}
    return equity, pd.Series(stats)