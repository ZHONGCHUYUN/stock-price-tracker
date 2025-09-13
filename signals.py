import pandas as pd

def macd_cross(df: pd.DataFrame):
    cross_up = (df["MACD"].shift(1) < df["MACD_SIGNAL"].shift(1)) & (df["MACD"] > df["MACD_SIGNAL"])
    cross_dn = (df["MACD"].shift(1) > df["MACD_SIGNAL"].shift(1)) & (df["MACD"] < df["MACD_SIGNAL"])
    return cross_up, cross_dn

def rsi_threshold(df: pd.DataFrame, low=30, high=70):
    buy = (df["RSI"].shift(1) < low) & (df["RSI"] >= low)
    sell = (df["RSI"].shift(1) > high) & (df["RSI"] <= high)
    return buy, sell

def trend_filter(df: pd.DataFrame):
    return df["EMA12"] > df["EMA26"]

def combine_long(df: pd.DataFrame):
    macd_up, _ = macd_cross(df)
    buy_rsi, _ = rsi_threshold(df)
    trend = trend_filter(df)
    return (macd_up | buy_rsi) & trend
