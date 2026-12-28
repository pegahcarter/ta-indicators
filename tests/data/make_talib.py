#!/usr/bin/env python
"""Write talib.csv: what TA-Lib gives for the first 500 rows of ohlcv/btc.csv.

Run from the repository root, with TA-Lib installed (pip install TA-Lib):

    python tests/data/make_talib.py

rsi, atr and macd are called without periods, so the file holds TA-Lib's own defaults.
"""
import os

import pandas as pd
import talib

HERE = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join("ohlcv", "btc.csv")).head(500)
high, low, close = df["high"], df["low"], df["close"]
macd, macd_signal, macd_histogram = talib.MACD(close)

pd.DataFrame({
    "sma": talib.SMA(close, 20),
    "ema": talib.EMA(close, 20),
    "rsi": talib.RSI(close),
    "atr": talib.ATR(high, low, close),
    "roc": talib.ROC(close, 10),
    "macd": macd,
    "macd_signal": macd_signal,
    "macd_histogram": macd_histogram,
    "rolling_sum": talib.SUM(close, 20),
    "rolling_max": talib.MAX(close, 20),
    "rolling_min": talib.MIN(close, 20),
    "sdev": talib.STDDEV(close, 20),
}).to_csv(os.path.join(HERE, "talib.csv"), index=False)
print("TA-Lib", talib.__version__)
