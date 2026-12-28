import os
import runpy
import sys
from types import SimpleNamespace

import pandas as pd
import pytest
from conftest import ROOT

COLUMNS = ["open", "high", "low", "close", "volume"]


def fake_ccxt(btc):
    """ ccxt, whose candles are lists that start with a time in milliseconds """
    times = pd.date_range("2026-01-01", periods=200, freq="h").astype("datetime64[ns]").astype("int64") // 10**6
    rows = [[int(time), *row] for time, row in zip(times, btc[COLUMNS].head(200).to_numpy())]
    exchange = SimpleNamespace(fetch_ohlcv=lambda symbol, timeframe, limit: rows[-limit:])
    return SimpleNamespace(kraken=lambda: exchange)


def fake_yfinance(btc):
    """ yfinance, whose candles have capitalized columns and a time zone on the index """
    df = btc[COLUMNS].head(500).rename(columns=str.capitalize)
    df.index = pd.date_range("2024-01-02", periods=500, tz="America/New_York", name="Date")
    return SimpleNamespace(Ticker=lambda symbol: SimpleNamespace(history=lambda period, interval: df))


@pytest.mark.parametrize(
    "example, module, fake, image",
    [
        ("exchange_candles.py", "ccxt", fake_ccxt, "bollinger.png"),
        ("yahoo_finance.py", "yfinance", fake_yfinance, "ichimoku.png"),
    ],
)
def test_example_runs(example, module, fake, image, btc, tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, module, fake(btc))
    monkeypatch.chdir(tmp_path)

    runpy.run_path(os.path.join(ROOT, "examples", example), run_name="__main__")

    assert (tmp_path / image).stat().st_size > 0


def test_every_example_is_tested():
    assert sorted(os.listdir(os.path.join(ROOT, "examples"))) == ["exchange_candles.py", "yahoo_finance.py"]
