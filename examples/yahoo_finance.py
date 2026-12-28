"""MACD and an Ichimoku cloud on daily candles from Yahoo Finance.

    pip install ta-indicators yfinance
    python examples/yahoo_finance.py
"""
import yfinance as yf

import ta_indicators as ta


def fetch_candles():
    df = yf.Ticker("AAPL").history(period="2y", interval="1d")
    # The dates are the index, which is named Datetime for intervals under a day
    return df.rename_axis("Date").reset_index()


df = fetch_candles()
df["macd_histogram"] = ta.macd_histogram(df["Close"])
print(df[["Date", "Close", "macd_histogram"]].tail())

cloud = ta.Ichimoku(df)  # column names can be in any letter case
cloud.build(tenkan_interval=9, kijun_interval=26, senkou_b_interval=52, displacement=26)
ax = cloud.plot(show=False)
ax.set_ylabel("AAPL price (USD)")
ax.figure.savefig("ichimoku.png")
