"""Compares the indicators with TA-Lib, using the values that data/make_talib.py saved.
The README's table of matches states what these tests check."""
import os

import numpy as np
import pandas as pd
import pytest
from conftest import ROOT

import ta_indicators as ta

N = 20
EXACT = {
    "sma": lambda df: ta.sma(df["close"], N),
    "rsi": lambda df: ta.rsi(df["close"]),
    "atr": lambda df: ta.atr(df["high"], df["low"], df["close"]),
    "roc": lambda df: ta.roc(df["close"], 10) * 100,  # TA-Lib gives a percentage
    "rolling_sum": lambda df: ta.rolling(df["close"], N, fn="sum"),
    "rolling_max": lambda df: ta.rolling(df["close"], N, fn="max"),
    "rolling_min": lambda df: ta.rolling(df["close"], N, fn="min"),
    # TA-Lib divides by n, and sdev by n - 1 as pandas does
    "sdev": lambda df: ta.sdev(df["close"], N) * np.sqrt((N - 1) / N),
}
# TA-Lib starts an EMA from a simple average and ta_indicators from the first price, so
# these agree once the start has faded
CONVERGING = {
    "ema": lambda df: ta.ema(df["close"], N),
    "macd": lambda df: ta.macd(df["close"]),
    "macd_signal": lambda df: ta.macd_signal(df["close"]),
    "macd_histogram": lambda df: ta.macd_histogram(df["close"]),
}


@pytest.fixture
def talib():
    return pd.read_csv(os.path.join(ROOT, "tests", "data", "talib.csv"))


@pytest.mark.parametrize("name", sorted(EXACT))
def test_matches_talib_on_every_row(name, btc, talib):
    got = EXACT[name](btc.head(len(talib)))

    # Also compares which rows are NaN
    np.testing.assert_allclose(got, talib[name], rtol=1e-7, atol=1e-7)


@pytest.mark.parametrize("name", sorted(CONVERGING))
def test_matches_talib_after_the_start(name, btc, talib):
    close = btc["close"].head(len(talib))
    difference = (CONVERGING[name](btc.head(len(talib))) - talib[name]).abs() / close

    assert difference[150:].max() < 1e-6
