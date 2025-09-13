import yfinance as yf
import pandas as pd
import plotly.graph_objs as go
from plotly.subplots import make_subplots


def fetch_stock_data(ticker, start_date, end_date):
    """
    Fetch historical stock data for a given ticker symbol between specified dates.

    Parameters:
    ticker (str): The stock ticker symbol.
    start_date (str): The start date in 'YYYY-MM-DD' format.
    end_date (str): The end date in 'YYYY-MM-DD' format.

    Returns:
    pd.DataFrame: A DataFrame containing the stock data.
    """
    stock_data = yf.download(ticker, start=start_date, end=end_date, group_by="ticker")
    stock_data.reset_index(inplace=True)
    if isinstance(stock_data.columns, pd.MultiIndex):
        stock_data.columns = ['_'.join(col).strip() if col[1] else col[0] for col in stock_data.columns]
    return stock_data


def plot_interactive_plot(all_ticker, all_stock_data, indicator_choices=None):
    if not all_stock_data:
        print("No stock data to plot.")
        return
    stock_data = all_stock_data[-1]
    ticker = all_ticker[-1]
    date_series = stock_data['Date']

    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.50, 0.18, 0.18, 0.14],
        subplot_titles=(f"{ticker} Candles + EMA/BB", "Volume", "MACD", "RSI / Stoch / ADX")
    )

    # Row 1: Price + overlays (distinct colors)
    fig.add_trace(go.Candlestick(
        x=date_series,
        open=stock_data[f'{ticker}_Open'],
        high=stock_data[f'{ticker}_High'],
        low=stock_data[f'{ticker}_Low'],
        close=stock_data[f'{ticker}_Close'],
        name="Candles"
    ), row=1, col=1)

    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_EMA12'], name='EMA 12',
                             mode='lines', line=dict(color='#1f77b4', width=1.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_EMA26'], name='EMA 26',
                             mode='lines', line=dict(color='#ff7f0e', width=1.5)), row=1, col=1)

    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_SMA20'], name='BB Mid (SMA20)',
                             mode='lines', line=dict(color='#2ca02c', width=1, dash='dot')), row=1, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_BB_UPPER'], name='BB Upper',
                             mode='lines', line=dict(color='#d62728', width=1)), row=1, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_BB_LOWER'], name='BB Lower',
                             mode='lines', line=dict(color='#9467bd', width=1)), row=1, col=1)

    # Row 2: Volume colored by up/down
    prev_close = stock_data[f'{ticker}_Close'].shift(1)
    vol_color = (stock_data[f'{ticker}_Close'] >= prev_close).map({True: '#2ca02c', False: '#d62728'}).fillna('#2ca02c')
    fig.add_trace(go.Bar(x=date_series, y=stock_data[f'{ticker}_Volume'], name='Volume',
                         marker_color=vol_color, opacity=0.6), row=2, col=1)

    # Row 3: MACD with colored histogram
    macd_hist_colors = (stock_data[f'{ticker}_MACD_HIST'] >= 0).map({True: '#2ca02c', False: '#d62728'})
    fig.add_trace(go.Bar(x=date_series, y=stock_data[f'{ticker}_MACD_HIST'], name='MACD Hist',
                         marker_color=macd_hist_colors, opacity=0.6), row=3, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_MACD'], name='MACD',
                             mode='lines', line=dict(color='#1f77b4', width=1.5)), row=3, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_MACD_SIGNAL'], name='Signal',
                             mode='lines', line=dict(color='#ff7f0e', width=1.2, dash='dash')), row=3, col=1)

    # Row 4: RSI, Stochastic, ADX
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_RSI'], name='RSI (14)',
                             mode='lines', line=dict(color='#17becf', width=1.5)), row=4, col=1)
    # RSI bands and shading
    fig.add_hline(y=70, line=dict(color='#d62728', width=1, dash='dot'), row=4, col=1)
    fig.add_hline(y=30, line=dict(color='#2ca02c', width=1, dash='dot'), row=4, col=1)

    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_STOCH_K'], name='%K',
                             mode='lines', line=dict(color='#9467bd', width=1), visible=True), row=4, col=1)
    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_STOCH_D'], name='%D',
                             mode='lines', line=dict(color='#8c564b', width=1, dash='dash'), visible=True), row=4, col=1)

    fig.add_trace(go.Scatter(x=date_series, y=stock_data[f'{ticker}_ADX14'], name='ADX (14)',
                             mode='lines', line=dict(color='#7f7f7f', width=1)), row=4, col=1)

    # Axes titles
    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=3, col=1)
    fig.update_yaxes(title_text="RSI / Stoch / ADX", row=4, col=1, range=[0, 100])

    # Layout tweaks
    fig.update_layout(
        height=1100,
        margin=dict(t=100, b=40, l=50, r=20),
        title_text=f"{ticker} — Technicals",
        title=dict(y=0.98, x=0.5, xanchor='center', yanchor='top'),
        # Only last subplot has an x-axis title; remove from first three
        xaxis=dict(title=None, rangeslider=dict(visible=False), rangebreaks=[dict(bounds=["sat","mon"])]),
        xaxis2=dict(title=None, rangebreaks=[dict(bounds=["sat","mon"])]),
        xaxis3=dict(title=None, rangebreaks=[dict(bounds=["sat","mon"])]),
        xaxis4=dict(title="Date", rangebreaks=[dict(bounds=["sat","mon"]) ]),
        # Move legend below the title and add a translucent background to avoid clashes
        legend=dict(orientation='h', yanchor='top', y=1.04, xanchor='left', x=0, bgcolor='rgba(255,255,255,0.6)'),
        showlegend=True
    )

    fig.show()


def calculate_technical_indicators(stock_data, ticker):
    """
    Calculate technical indicators for the stock data.

    Parameters:
    stock_data (pd.DataFrame): The stock data DataFrame.

    Returns:
    pd.DataFrame: The stock data with added technical indicators.
    """
    close_series = stock_data[f'{ticker}_Close']
    high_series = stock_data[f'{ticker}_High']
    low_series = stock_data[f'{ticker}_Low']
    vol_series = stock_data[f'{ticker}_Volume']

    # Exponential Moving Averages for MACD inputs
    stock_data[f'{ticker}_EMA12'] = close_series.ewm(span=12, adjust=False).mean()
    stock_data[f'{ticker}_EMA26'] = close_series.ewm(span=26, adjust=False).mean()

    # MACD (12,26,9)
    stock_data[f'{ticker}_MACD'] = stock_data[f'{ticker}_EMA12'] - stock_data[f'{ticker}_EMA26']
    stock_data[f'{ticker}_MACD_SIGNAL'] = stock_data[f'{ticker}_MACD'].ewm(span=9, adjust=False).mean()
    stock_data[f'{ticker}_MACD_HIST'] = stock_data[f'{ticker}_MACD'] - stock_data[f'{ticker}_MACD_SIGNAL']

    # Bollinger Bands (20, 2)
    stock_data[f'{ticker}_SMA20'] = close_series.rolling(window=20).mean()
    stock_data[f'{ticker}_BB_STD20'] = close_series.rolling(window=20).std()
    stock_data[f'{ticker}_BB_UPPER'] = stock_data[f'{ticker}_SMA20'] + 2 * stock_data[f'{ticker}_BB_STD20']
    stock_data[f'{ticker}_BB_LOWER'] = stock_data[f'{ticker}_SMA20'] - 2 * stock_data[f'{ticker}_BB_STD20']

    # Keep simple SMAs as well if you want
    stock_data[f'{ticker}_SMA50'] = close_series.rolling(window=50).mean()

    # RSI (Wilder's smoothing)
    stock_data[f'{ticker}_RSI'] = compute_rsi(close_series, period=14)

    # ATR, ADX, +DI, -DI
    atr, adx, plus_di, minus_di = compute_atr_adx(high_series, low_series, close_series, period=14)
    stock_data[f'{ticker}_ATR14'] = atr
    stock_data[f'{ticker}_ADX14'] = adx
    stock_data[f'{ticker}_PLUS_DI14'] = plus_di
    stock_data[f'{ticker}_MINUS_DI14'] = minus_di

    # Stochastic %K/%D
    k, d = compute_stochastic(high_series, low_series, close_series, k_period=14, d_period=3)
    stock_data[f'{ticker}_STOCH_K'] = k
    stock_data[f'{ticker}_STOCH_D'] = d

    # OBV
    stock_data[f'{ticker}_OBV'] = compute_obv(close_series, vol_series)

    return stock_data


def compute_rsi(series, period=14):
    """
    Compute the Relative Strength Index (RSI) for a given series.

    Parameters:
    series (pd.Series): The price series.
    period (int): The number of periods to use for RSI calculation.

    Returns:
    pd.Series: The RSI values.
    """
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    # Wilder's smoothing (equivalent to EMA with alpha=1/period)
    avg_gain = gain.ewm(alpha=1/period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, adjust=False).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


# --- Additional indicator helpers ---

def compute_atr_adx(high, low, close, period=14):
    """Compute ATR and ADX using Wilder's smoothing."""
    prev_close = close.shift(1)
    tr = pd.concat([
        (high - low),
        (high - prev_close).abs(),
        (low - prev_close).abs()
    ], axis=1).max(axis=1)

    atr = tr.ewm(alpha=1/period, adjust=False).mean()

    # Directional movement
    up_move = high.diff()
    down_move = -low.diff()
    plus_dm = ((up_move > down_move) & (up_move > 0)) * up_move
    minus_dm = ((down_move > up_move) & (down_move > 0)) * down_move

    plus_di = 100 * (plus_dm.ewm(alpha=1/period, adjust=False).mean() / atr)
    minus_di = 100 * (minus_dm.ewm(alpha=1/period, adjust=False).mean() / atr)

    dx = ( (plus_di - minus_di).abs() / (plus_di + minus_di) ) * 100
    adx = dx.ewm(alpha=1/period, adjust=False).mean()
    return atr, adx, plus_di, minus_di


def compute_stochastic(high, low, close, k_period=14, d_period=3):
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()
    k = 100 * (close - lowest_low) / (highest_high - lowest_low)
    d = k.rolling(window=d_period).mean()
    return k, d


def compute_obv(close, volume):
    direction = close.diff().fillna(0).apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    obv = (direction * volume).cumsum()
    return obv


def __main__():
    all_stock_data = []
    start_date = input("Enter the start date (YYYY-MM-DD, by default 2025-01-01):") or '2025-01-01'
    current_date = input("Enter the end date (YYYY-MM-DD, by default current date):") or pd.to_datetime('today').date()

    all_tickers = []

    while True:
        ticker = input("Enter a stock ticker symbol (or 'exit' to quit): ").upper()
        if ticker.lower() == 'exit':
            break
        elif not ticker.isalpha():
            print("Invalid ticker symbol. Please enter a valid stock ticker.")
            continue
        elif yf.Ticker(ticker).info.get('regularMarketPrice') is None:
            print("Ticker not found. Please enter a valid stock ticker.")
            continue
        stock_data = fetch_stock_data(ticker, start_date, current_date)
        calculate_technical_indicators(stock_data, ticker)

        all_tickers.append(ticker)
        all_stock_data.append(stock_data)
        plot_interactive_plot(all_tickers, all_stock_data)


if __name__ == "__main__":
    __main__()
