"""MACD and an Ichimoku cloud on daily candles from Yahoo Finance.

    pip install ta-indicators yfinance
    python examples/yahoo_finance.py
"""
import yfinance as yf

from ta_indicators.indicators import Ichimoku, macd_histogram


def fetch_candles():
    df = yf.Ticker("AAPL").history(period="2y", interval="1d")
    # The dates are the index, which is named Datetime for intervals under a day
    return df.rename_axis("Date").reset_index()


df = fetch_candles()
df["macd_histogram"] = macd_histogram(df["Close"], slow=26, fast=12, signal=9)
print(df[["Date", "Close", "macd_histogram"]].tail())

cloud = Ichimoku(df)  # column names can be in any letter case
cloud.build(tenkan_interval=9, kijun_interval=26, senkou_b_interval=52, displacement=26)
ax = cloud.plot(show=False)
ax.set_ylabel("AAPL price (USD)")
ax.figure.savefig("ichimoku.png")
