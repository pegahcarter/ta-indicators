import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators import atr, sma


def reference_atr(df, n):
    """ Wilder's ATR as a plain Python loop """
    high, low, close = (df[col].tolist() for col in ("high", "low", "close"))
    true_range = [
        max(high[i] - low[i], abs(high[i] - close[i - 1]), abs(low[i] - close[i - 1]))
        for i in range(1, len(df))
    ]
    average = sum(true_range[:n]) / n
    out = [np.nan] * n + [average]
    for value in true_range[n:]:
        average = (average * (n - 1) + value) / n
        out.append(average)
    return np.array(out)


@pytest.mark.parametrize("n", [1, 2, 14])
def test_matches_reference(btc, n):
    got = atr(btc["high"], btc["low"], btc["close"], n=n)

    np.testing.assert_allclose(got, reference_atr(btc, n), rtol=1e-9)


def test_uses_previous_close_for_gaps():
    df = pd.DataFrame(
        {"high": [10.0, 22.0, 23.0], "low": [9.0, 21.0, 22.0], "close": [10.0, 21.5, 22.5]}
    )

    got = atr(df["high"], df["low"], df["close"], n=1)

    # Candle 1 gaps up: |22 - 10| beats high - low
    assert got.tolist()[1:] == [12.0, 1.5]


def test_series_input_keeps_index():
    index = pd.date_range("2022-04-01", periods=5, freq="5min")
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], index=index)

    got = atr(s + 1, s - 1, s, n=2)

    assert isinstance(got, pd.Series)
    assert got.index.equals(index)


def test_missing_candle_is_skipped(btc):
    df = btc.head(100)
    gap = df.copy()
    gap.loc[40, ["high", "low"]] = np.nan

    got = atr(gap["high"], gap["low"], gap["close"], n=14)

    # The candle after it still has a previous close, so only row 40 is lost
    expected = atr(df["high"], df["low"], df["close"], n=14)
    assert np.flatnonzero(np.isnan(got)).tolist() == [*range(14), 40]
    np.testing.assert_array_equal(got[:40], expected[:40])


@pytest.mark.parametrize("length", [0, 1, 5])
def test_too_few_candles_give_nan(length):
    price = np.arange(float(length))

    assert np.isnan(atr(price + 1, price, price, n=5)).tolist() == [True] * length


def test_period_must_be_positive():
    with pytest.raises(ValueError):
        atr(np.ones(3), np.ones(3), np.ones(3), n=0)


def test_simple_average_of_the_true_range(btc):
    """The changelog gives this as the way to get a simple average instead of Wilder's"""
    high, low, close = btc["high"], btc["low"], btc["close"]
    previous = close.shift(1)
    true_range = pd.concat(
        [high - low, (high - previous).abs(), (low - previous).abs()], axis=1
    ).max(axis=1)

    got = sma(atr(high, low, close, n=1), 14)

    assert got.first_valid_index() == 14
    np.testing.assert_allclose(got[14:], true_range.rolling(14).mean()[14:], rtol=1e-9)
