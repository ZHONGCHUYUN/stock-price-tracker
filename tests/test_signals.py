import pandas as pd
from signals import macd_cross, rsi_threshold, trend_filter, combine_long

def test_macd_cross_shapes():
    df = pd.DataFrame({"MACD":[-1,-.5,.1,.2], "MACD_SIGNAL":[0,0,0,0]})
    up, dn = macd_cross(df)
    assert len(up) == len(dn) == len(df)

def test_rsi_threshold_flags():
    df = pd.DataFrame({"RSI":[25,29,30,35,80,71,69]})
    buy, sell = rsi_threshold(df, low=30, high=70)
    assert buy.any()
    assert sell.any()

def test_trend_filter_and_combine():
    df = pd.DataFrame({
        "EMA12":[1,2,3,4],
        "EMA26":[2,2,2,2],
        "MACD":[-1,0,1,2],
        "MACD_SIGNAL":[-2,-1,0,1],
        "RSI":[20,40,60,80],
    })
    trend = trend_filter(df)
    assert isinstance(trend, pd.Series)
    sig = combine_long(df)
    assert isinstance(sig, pd.Series)