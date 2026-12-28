import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators import td_sequential


def test_one_value_per_input_row():
    assert len(td_sequential(np.arange(10.0), n=2)) == 10


def test_first_n_values_are_zero():
    assert list(td_sequential(np.arange(10.0), n=3))[:3] == [0, 0, 0]


def test_monotonic_series_counts_up_by_one_per_row():
    assert list(td_sequential(np.arange(8.0), n=2)) == [0, 0, 1, 2, 3, 4, 5, 6]


def test_count_restarts_at_one_when_the_comparison_flips():
    # close[i-2] > close[i] flips from False to True at index 4
    src = np.array([1.0, 2.0, 3.0, 4.0, 2.0, 1.0, 0.0])

    got = list(td_sequential(src, n=2))

    assert got[:4] == [0, 0, 1, 2]
    assert got[4] == 1


def test_series_input_returns_a_series_on_the_same_index():
    s = pd.Series(np.arange(6.0), index=list("abcdef"))

    got = td_sequential(s, n=2)

    assert isinstance(got, pd.Series)
    assert got.index.tolist() == list("abcdef")


@pytest.mark.parametrize("length", [0, 1, 4])
def test_data_with_no_price_to_compare_is_all_zeros(length):
    # Regression for #66
    src = pd.Series(np.arange(float(length)))

    got = td_sequential(src, n=4)

    assert got.index.equals(src.index)
    assert got.tolist() == [0] * length


def test_signed_count_is_negative_while_the_price_is_lower():
    # Regression for #62
    src = np.array([1.0, 2.0, 3.0, 4.0, 2.0, 1.0, 0.0, 1.0, 5.0])

    assert td_sequential(src, n=2, signed=True).tolist() == [0, 0, 1, 2, -1, -2, -3, 1, 2]


@pytest.mark.parametrize("n", [1, 4, 9])
def test_signed_count_matches_a_loop_and_keeps_the_unsigned_size(btc, n):
    close = btc["close"]
    expected = [0] * n
    for i in range(n, len(close)):
        direction = -1 if close[i] < close[i - n] else 1
        same = expected[-1] * direction > 0
        expected.append(expected[-1] + direction if same else direction)

    got = td_sequential(close, n=n, signed=True)

    assert got.tolist() == expected
    assert got.abs().tolist() == td_sequential(close, n=n).tolist()
