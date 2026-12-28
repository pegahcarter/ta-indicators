import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators.roc import roc


@pytest.mark.parametrize("n", [1, 2, 20])
def test_matches_pct_change(btc, n):
    close = btc["close"]

    got = roc(close, n=n)

    assert np.isnan(got[:n]).all()
    assert np.allclose(got[n:], close.pct_change(n)[n:])


def test_doubling_series():
    got = roc(pd.Series([1.0, 2.0, 4.0, 8.0, 16.0]), n=2)

    np.testing.assert_array_equal(got, [np.nan, np.nan, 3.0, 3.0, 3.0])


def test_integer_input_is_not_truncated():
    np.testing.assert_array_equal(roc(np.array([2, 3, 4]), n=1), [np.nan, 0.5, 1 / 3])


@pytest.mark.parametrize("n", [3, 4])
def test_period_at_or_past_the_end_gives_nan(n):
    np.testing.assert_array_equal(roc(np.array([1.0, 2.0, 4.0]), n=n), [np.nan] * 3)


def test_input_is_not_modified():
    src = pd.Series([1.0, 2.0, 4.0])

    roc(src, n=1)

    assert src.tolist() == [1.0, 2.0, 4.0]
