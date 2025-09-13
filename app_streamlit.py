import streamlit as st
from data import fetch
from indicators import ema, rsi_wilder, macd, bollinger
from visualize import price_with_overlays, two_panel_macd_or_rsi

st.set_page_config(page_title="Stock Technicals", layout="wide")

st.title("📈 Stock Technical Explorer")
col = st.columns(3)

ticker = col[0].text_input("Ticker", "AAPL").upper()
start = col[1].text_input("Start", "2024-01-01")
end = col[2].text_input("End (optional)", "")

pane = st.selectbox("Lower panel", ["MACD", "RSI"], index=0)

if st.button("Run"):
    df = fetch(ticker, start, end or None)
    df["EMA12"] = ema(df["Close"], 12)
    df["EMA26"] = ema(df["Close"], 26)
    df["RSI"] = rsi_wilder(df["Close"], 14)
    m, s, h = macd(df["Close"])
    df["MACD"], df["MACD_SIGNAL"], df["MACD_HIST"] = m, s, h
    mid, up, low = bollinger(df["Close"], 20, 2)
    df["BB_MID"], df["BB_UP"], df["BB_LOW"] = mid, up, low
    st.plotly_chart(price_with_overlays(df, f"{ticker} Price"), use_container_width=True)
    st.plotly_chart(two_panel_macd_or_rsi(df, pane), use_container_width=True)
