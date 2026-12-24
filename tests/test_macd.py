import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators import macd, macd_histogram, macd_signal


def pandas_macd(src, slow, fast, signal):
    """ The MACD line, signal line and histogram """
    src = pd.Series(src, dtype=float)
    line = (
        src.ewm(span=fast, adjust=False).mean() - src.ewm(span=slow, adjust=False).mean()
    )
    signal_line = line.ewm(span=signal, adjust=False).mean()
    return line, signal_line, line - signal_line


def check(src, slow, fast, signal):
    line, signal_line, histogram = pandas_macd(src, slow, fast, signal)

    np.testing.assert_allclose(macd(src, slow, fast), line, atol=1e-9)
    np.testing.assert_allclose(macd_signal(src, slow, fast, signal), signal_line, atol=1e-9)
    np.testing.assert_allclose(macd_histogram(src, slow, fast, signal), histogram, atol=1e-9)


@pytest.mark.parametrize("periods", [(25, 13, 9), (26, 12, 9), (5, 3, 1)])
def test_matches_pandas(btc, periods):
    check(btc["close"], *periods)


def test_defaults_are_the_macd_defaults_and_a_signal_of_9(btc):
    close = btc["close"]
    _, signal_line, histogram = pandas_macd(close, 25, 13, 9)

    np.testing.assert_allclose(macd_signal(close), signal_line, atol=1e-9)
    np.testing.assert_allclose(macd_histogram(close), histogram, atol=1e-9)


def test_periods_longer_than_the_data():
    check(np.array([1.0, 4.0, 2.0, 8.0]), 100, 50, 20)


@pytest.mark.parametrize(
    "src",
    [
        [np.nan, 1.0, 2.0, 4.0, 3.0],
        [1.0, np.nan, np.nan, 4.0, 5.0, 2.0],
        [np.nan, np.nan],
    ],
)
def test_nan_matches_pandas(src):
    check(np.array(src), 4, 2, 3)


@pytest.mark.parametrize("fn", [macd_signal, macd_histogram])
def test_empty_input(fn):
    assert fn(np.array([])).tolist() == []

    got = fn(pd.Series([], dtype=float))
    assert isinstance(got, pd.Series) and got.empty


@pytest.mark.parametrize("fn", [macd_signal, macd_histogram])
def test_takes_a_list(fn):
    src = [1.0, 4.0, 2.0, 8.0]

    assert fn(src, 4, 2, 3).tolist() == fn(np.array(src), 4, 2, 3).tolist()


@pytest.mark.parametrize("fn", [macd_signal, macd_histogram])
def test_signal_must_be_positive(fn):
    with pytest.raises(ValueError):
        fn([1.0, 2.0], signal=0)
