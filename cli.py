import argparse
from data import fetch
from indicators import ema, rsi_wilder, macd, bollinger
from visualize import price_with_overlays, two_panel_macd_or_rsi
from signals import combine_long
from backtest import backtest_long_only

def run_chart(ticker, start, end=None, pane="MACD"):
    df = fetch(ticker, start, end)
    df["EMA12"] = ema(df["Close"], 12)
    df["EMA26"] = ema(df["Close"], 26)
    df["RSI"] = rsi_wilder(df["Close"], 14)
    m, s, h = macd(df["Close"])
    df["MACD"], df["MACD_SIGNAL"], df["MACD_HIST"] = m, s, h
    mid, up, low = bollinger(df["Close"], 20, 2)
    df["BB_MID"], df["BB_UP"], df["BB_LOW"] = mid, up, low
    price_with_overlays(df, f"{ticker} Price").show()
    two_panel_macd_or_rsi(df, pane).show()

def run_backtest(ticker, start, end=None):
    df = fetch(ticker, start, end)
    df["EMA12"] = ema(df["Close"], 12)
    df["EMA26"] = ema(df["Close"], 26)
    df["RSI"] = rsi_wilder(df["Close"], 14)
    m, s, h = macd(df["Close"])
    df["MACD"], df["MACD_SIGNAL"], df["MACD_HIST"] = m, s, h
    sig = combine_long(df)
    equity, stats = backtest_long_only(df, sig)
    print(stats)
    return equity

def main():
    p = argparse.ArgumentParser(prog="stock-tool")
    sub = p.add_subparsers(dest="cmd")

    runp = sub.add_parser("run"); runp.add_argument("ticker"); runp.add_argument("--start", default="2024-01-01"); runp.add_argument("--end"); runp.add_argument("--pane", choices=["MACD", "RSI"], default="MACD")
    scr = sub.add_parser("screen"); scr.add_argument("tickers", nargs="+"); scr.add_argument("--start", default="2024-01-01"); scr.add_argument("--end")
    bt = sub.add_parser("backtest"); bt.add_argument("ticker"); bt.add_argument("--start", default="2024-01-01"); bt.add_argument("--end")

    args = p.parse_args()
    if args.cmd == "run":
        run_chart(args.ticker, args.start, args.end, args.pane)
    elif args.cmd == "screen":
        from screener import screen
        print(screen(args.tickers, args.start, args.end))
    elif args.cmd == "backtest":
        run_backtest(args.ticker, args.start, args.end)
    else:
        p.print_help()

if __name__ == "__main__":
    main()