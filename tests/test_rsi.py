import numpy as np
import pandas as pd
import pytest

from ta_indicators.indicators.rsi import rsi


def test_integer_input_is_not_truncated():
    # Regression for #41
    ints = pd.Series([1, 3, 2, 5, 4, 6, 8, 7])

    out = rsi(ints, n=2)

    assert out.dtype == float
    np.testing.assert_allclose(out, rsi(ints.astype(float).tolist(), n=2))


def test_seed_is_the_mean_of_the_first_n_changes():
    # Regression for #61. The changes are [2, -1, 3, -1]
    out = rsi([1.0, 3.0, 2.0, 5.0, 4.0], n=2)

    assert np.isnan(out[:2]).all()
    # Gains average 2 / 2 and losses 1 / 2, then (1 + 3) / 2 and (0.5 + 0) / 2,
    # then (2 + 0) / 2 and (0.25 + 1) / 2
    np.testing.assert_allclose(
        out[2:], [100 - 100 / (1 + 1 / 0.5), 100 - 100 / (1 + 2 / 0.25), 100 - 100 / (1 + 1 / 0.625)]
    )


@pytest.mark.parametrize("n", [1, 2, 14])
def test_no_value_depends_on_later_prices(btc, n):
    # Regression for #61
    close = btc["close"].to_numpy()[:60]
    full = rsi(close, n=n)

    for end in range(1, len(close)):
        assert_same(rsi(close[:end], n=n), full[:end])


def loop_rsi(src, n=2):
    """ Wilder's RSI as a plain Python loop, as the reference """
    src = [float(x) for x in src]
    deltas = np.diff(src)
    _rsi = np.full(len(src), np.nan)
    if len(src) <= n:
        return _rsi
    seed = deltas[:n]
    up = seed[seed > 0].sum() / n
    down = -seed[seed < 0].sum() / n

    with np.errstate(all="ignore"):
        _rsi[n] = 100.0 - 100.0 / (1.0 + up / down)
        for i in range(n + 1, len(src)):
            delta = deltas[i - 1]
            if delta > 0:
                up_val, down_val = delta, 0
            else:
                up_val, down_val = 0, -delta
            up = (up * (n - 1) + up_val) / n
            down = (down * (n - 1) + down_val) / n
            _rsi[i] = 100.0 - 100.0 / (1.0 + up / down)
    return _rsi


def assert_same(got, expected):
    np.testing.assert_array_equal(np.isnan(got), np.isnan(expected))
    np.testing.assert_allclose(got, expected, rtol=1e-12)


@pytest.mark.parametrize("n", [1, 2, 14, 50])
def test_matches_loop(btc, n):
    close = btc["close"]

    got = rsi(close, n=n)

    assert isinstance(got, pd.Series)
    assert got.index.equals(close.index)
    assert_same(got, loop_rsi(close, n))


@pytest.mark.parametrize("length", [0, 1, 2, 13, 14, 15, 16, 46, 47, 100])
def test_lengths_around_the_seed_and_blocks(length):
    src = 100 + np.random.default_rng(length).normal(size=length).cumsum()

    with np.errstate(all="ignore"):
        got = rsi(src, n=14)

    assert len(got) == length
    assert_same(got, loop_rsi(src, 14))


def test_n_equal_to_length():
    src = [1.0, 3.0, 2.0, 5.0]

    assert_same(rsi(src, n=4), loop_rsi(src, 4))


@pytest.mark.parametrize(
    "src",
    [
        [1.0, 2.0, np.nan, 3.0, 4.0, 2.0, 5.0, 6.0],
        [1.0, 2.0, 3.0, 4.0, 2.0, np.nan, 5.0, 6.0],
        [1.0, 2.0, 3.0, 4.0, 2.0, 5.0, 6.0, np.nan],
        [1.0, 2.0, 3.0, 4.0, 2.0, np.inf, 5.0, 6.0],
        [1.0, 2.0, 3.0, 4.0, 2.0, -np.inf, 5.0, 6.0],
    ],
)
@pytest.mark.parametrize("n", [1, 2, 3])
def test_non_finite_input_follows_the_loop(src, n):
    with np.errstate(all="ignore"):
        got = rsi(src, n=n)

    assert_same(got, loop_rsi(src, n))


def test_flat_and_rising_series():
    with np.errstate(all="ignore"):
        rising = rsi(np.arange(10.0), n=3)
        flat = rsi(np.ones(10), n=3)

    assert np.isnan(rising[:3]).all()
    assert rising[3:].tolist() == [100.0] * 7
    assert np.isnan(flat).all()


def test_long_series_is_stable():
    rng = np.random.default_rng(6)
    src = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 200_000)))

    assert_same(rsi(src, n=14), loop_rsi(src, 14))


def test_list_series_and_array_agree():
    src = [1.0, 3.0, 2.0, 5.0, 4.0, 6.0]

    assert_same(rsi(np.array(src), 2), rsi(src, 2))
    assert_same(rsi(pd.Series(src), 2), rsi(src, 2))


def test_window_must_be_positive():
    with pytest.raises(ValueError):
        rsi([1.0, 2.0, 3.0], n=0)
