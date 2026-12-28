"""RSI and Bollinger Bands on hourly candles from a crypto exchange.

    pip install ta-indicators ccxt
    python examples/exchange_candles.py
"""
import ccxt
import pandas as pd

from ta_indicators.indicators import Bollinger, rsi


def fetch_candles():
    # Another exchange works the same way, such as ccxt.binance()
    rows = ccxt.kraken().fetch_ohlcv("BTC/USDT", timeframe="1h", limit=200)
    df = pd.DataFrame(rows, columns=["date", "open", "high", "low", "close", "volume"])
    df["date"] = pd.to_datetime(df["date"], unit="ms")  # exchanges send milliseconds
    return df


df = fetch_candles()
df["rsi14"] = rsi(df["close"], n=14)
print(df[["date", "close", "rsi14"]].tail())

bands = Bollinger(df)
bands.build(n=20, ndev=2)
ax = bands.plot(show=False)
ax.set_ylabel("BTC price (USDT)")
ax.figure.savefig("bollinger.png")
