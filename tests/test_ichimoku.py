import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators.ichimoku import Ichimoku

TENKAN, KIJUN, SENKOU_B, DISPLACEMENT = 20, 60, 120, 30


def midpoint(df, n):
    return (df["high"].rolling(n).max() + df["low"].rolling(n).min()) / 2


def build(df):
    i = Ichimoku(df.copy())
    i.build(TENKAN, KIJUN, SENKOU_B, DISPLACEMENT)
    return i


def test_lines_use_highest_high_and_lowest_low(btc):
    lines = build(btc).ichimoku

    for key, n in [("tenkan", TENKAN), ("kijun", KIJUN)]:
        got = lines[key].dropna()
        assert np.allclose(got, midpoint(btc, n).loc[got.index])


def test_spans_are_shifted_into_future_rows(btc):
    i = build(btc)
    last = len(btc) - 1

    # Future rows hold dates but no candles or base lines
    assert i.df.index[-1] == last + DISPLACEMENT
    assert i.df["close"].iloc[-DISPLACEMENT:].isna().all()
    assert i.ichimoku["tenkan"].iloc[-DISPLACEMENT:].isna().all()
    assert pd.api.types.is_datetime64_any_dtype(i.df["date"])

    senkou_a = (midpoint(btc, TENKAN) + midpoint(btc, KIJUN)) / 2
    assert np.isclose(i.ichimoku["senkou_a"].iloc[-1], senkou_a.iat[last])
    assert np.isclose(i.ichimoku["senkou_b"].iloc[-1], midpoint(btc, SENKOU_B).iat[last])


def test_chikou_is_close_shifted_back(btc):
    i = build(btc)

    chikou = i.ichimoku["chikou"]
    k = chikou.index[0]
    assert chikou.iat[0] == btc["close"].iat[k + DISPLACEMENT]


def test_readme_example_plots(btc):
    i = Ichimoku(btc, interval=24)
    i.build(TENKAN, KIJUN, SENKOU_B, DISPLACEMENT)
    i.plot()


def test_cloud_is_drawn_behind_the_candles(btc):
    build(btc.tail(200)).plot()

    ax = plt.gca()
    clouds = [collection.get_zorder() for collection in ax.collections]
    assert len(clouds) == 2
    assert max(clouds) < min(patch.get_zorder() for patch in ax.patches)


@pytest.mark.parametrize(
    "tenkan, kijun, senkou_b", [(20, 200, 120), (200, 60, 120), (20, 60, 200)]
)
def test_rows_without_a_full_window_are_dropped(btc, tenkan, kijun, senkou_b):
    i = Ichimoku(btc)
    lines = i.build(tenkan, kijun, senkou_b, DISPLACEMENT)

    assert i.df.index[0] == 200 + DISPLACEMENT
    rows = range(len(btc) + DISPLACEMENT)
    senkou_a = (midpoint(btc, tenkan) + midpoint(btc, kijun)) / 2
    expected = {
        "tenkan": midpoint(btc, tenkan),
        "kijun": midpoint(btc, kijun),
        "senkou_a": senkou_a.reindex(rows).shift(DISPLACEMENT),
        "senkou_b": midpoint(btc, senkou_b).reindex(rows).shift(DISPLACEMENT),
    }
    for key, line in expected.items():
        assert np.allclose(lines[key], line.reindex(i.df.index), equal_nan=True), key
        # The base lines have no value in the future rows
        future = DISPLACEMENT if key in ("tenkan", "kijun") else 0
        assert lines[key].isna().sum() == future, key


@pytest.mark.parametrize("windows", [(101, 60, 52), (20, 101, 52), (20, 60, 101)])
def test_a_window_longer_than_the_data_raises(btc, windows):
    with pytest.raises(AssertionError, match="101 rows"):
        Ichimoku(btc.tail(100)).build(*windows, DISPLACEMENT)
