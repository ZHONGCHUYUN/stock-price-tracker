import plotly.graph_objs as go
from plotly.subplots import make_subplots

def price_with_overlays(df, title="Price", show_bb=True, show_ema=True):
    fig = make_subplots(rows=1, cols=1)
    fig.add_trace(
        go.Candlestick(
            x=df["Date"], open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            name="Candles", increasing_line_color="#2ca02c", decreasing_line_color="#d62728"
        )
    )
    if show_ema and {"EMA12", "EMA26"}.issubset(df.columns):
        fig.add_trace(go.Scatter(x=df["Date"], y=df["EMA12"], name="EMA 12", mode="lines"))
        fig.add_trace(go.Scatter(x=df["Date"], y=df["EMA26"], name="EMA 26", mode="lines"))
    if show_bb and {"BB_MID", "BB_UP", "BB_LOW"}.issubset(df.columns):
        fig.add_trace(go.Scatter(x=df["Date"], y=df["BB_MID"], name="BB Mid", mode="lines", line=dict(dash="dot")))
        fig.add_trace(go.Scatter(x=df["Date"], y=df["BB_UP"], name="BB Upper", mode="lines"))
        fig.add_trace(go.Scatter(x=df["Date"], y=df["BB_LOW"], name="BB Lower", mode="lines"))
    fig.update_layout(title=title, xaxis=dict(rangeslider=dict(visible=False)))
    return fig

def two_panel_macd_or_rsi(df, mode: str = "MACD"):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.05)

    fig.add_trace(go.Candlestick(x=df["Date"], open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
                                 increasing_line_color="#2ca02c", decreasing_line_color="#d62728"), row=1, col=1)

    if mode.upper() == "MACD" and {"MACD", "MACD_SIGNAL", "MACD_HIST"}.issubset(df.columns):
        hist_color = ["#2ca02c" if v >= 0 else "#d62728" for v in df["MACD_HIST"]]
        fig.add_trace(go.Bar(x=df["Date"], y=df["MACD_HIST"], marker_color=hist_color, name="MACD Hist"), row=2, col=1)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["MACD"], name="MACD", mode="lines"), row=2, col=1)
        fig.add_trace(go.Scatter(x=df["Date"], y=df["MACD_SIGNAL"], name="Signal", mode="lines", line=dict(dash="dash")), row=2, col=1)
    else:
        if "RSI" in df:
            fig.add_trace(go.Scatter(x=df["Date"], y=df["RSI"], name="RSI (14)", mode="lines"), row=2, col=1)
            fig.add_hline(y=70, line=dict(color="#d62728", dash="dot"), row=2, col=1)
            fig.add_hline(y=30, line=dict(color="#2ca02c", dash="dot"), row=2, col=1)

    fig.update_layout(xaxis=dict(rangeslider=dict(visible=False)))
    return fig
