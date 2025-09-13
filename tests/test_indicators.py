import pandas as pd
from indicators import ema, rsi_wilder

def test_ema_monotonicity():
    s = pd.Series([1,2,3,4,5,6,7,8,9,10], dtype=float)
    e = ema(s, 3)
    assert e.notna().sum() == len(s)
    assert (e.diff().dropna() >= 0).all()

def test_rsi_bounds():
    s = pd.Series([1,2,3,4,5,6,7,8,7,6,5,6,7,8,9], dtype=float)
    r = rsi_wilder(s, 14)
    assert r.max() <= 100 + 1e-6
    assert r.min() >= 0 - 1e-6
