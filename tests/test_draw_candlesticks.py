import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.dates import date2num

from ta_indicators.utils import draw_candlesticks


def frame():
    return pd.DataFrame(
        {
            "date": ["2019:01:01 00:00:00", "2019:01:01 01:00:00", "2019:01:01 02:00:00"],
            "open": [10.0, 12.0, 11.0],
            "high": [13.0, 14.0, 12.0],
            "low": [9.0, 10.0, 8.0],
            "close": [12.0, 11.0, 11.0],
        }
    )


def test_one_line_and_one_rectangle_per_candle():
    _, ax = plt.subplots()

    lines, patches = draw_candlesticks(ax, frame())

    assert len(lines) == len(patches) == 3


def test_up_candles_are_green_and_down_candles_red():
    _, ax = plt.subplots()

    _, patches = draw_candlesticks(ax, frame())

    # close above open, below open, equal to open
    assert [p.get_facecolor()[:3] for p in patches] == [
        (0.0, 0.5, 0.0), (1.0, 0.0, 0.0), (0.0, 0.5, 0.0)
    ]


def test_wick_spans_low_to_high_and_body_spans_open_to_close():
    _, ax = plt.subplots()

    lines, patches = draw_candlesticks(ax, frame())

    assert list(lines[0].get_ydata()) == [9.0, 13.0]
    assert (patches[0].get_y(), patches[0].get_height()) == (10.0, 2.0)
    assert (patches[1].get_y(), patches[1].get_height()) == (11.0, 1.0)


def test_rows_with_nan_are_skipped():
    df = frame()
    df.loc[1, "close"] = float("nan")
    _, ax = plt.subplots()

    lines, _ = draw_candlesticks(ax, df)

    assert len(lines) == 2


def test_does_not_modify_the_caller_frame():
    df = frame()
    _, ax = plt.subplots()

    draw_candlesticks(ax, df)

    assert df["date"].tolist() == frame()["date"].tolist()


def candles(dates):
    return pd.DataFrame({"date": dates, "open": 1.0, "high": 3.0, "low": 0.5, "close": 2.0})


@pytest.mark.parametrize(
    "dates, gap",
    [
        (pd.date_range("2019-01-01", periods=5, freq="5min"), 5 / 1440),
        (pd.date_range("2019-01-01", periods=5, freq="h"), 1 / 24),
        (pd.date_range("2019-01-01", periods=5, freq="D"), 1),
        (pd.date_range("2019-01-01", periods=5, freq="7D"), 7),
        # Weekends leave wider gaps, and the order of the rows does not matter
        (pd.bdate_range("2019-01-01", periods=10)[::-1], 1),
        # A single date has no gap, so the body is as wide as a daily candle's
        (pd.to_datetime(["2019-01-01"]), 1),
        (pd.to_datetime(["2019-01-01", "2019-01-01"]), 1),
    ],
)
def test_body_is_centred_and_0_8_of_the_usual_gap_wide(dates, gap):
    _, ax = plt.subplots()

    _, patches = draw_candlesticks(ax, candles(dates))

    assert np.allclose([p.get_width() for p in patches], 0.8 * gap)
    centres = [p.get_x() + p.get_width() / 2 for p in patches]
    assert np.allclose(centres, date2num(dates), rtol=0, atol=1e-6)


def test_no_candles_draws_nothing():
    _, ax = plt.subplots()

    assert draw_candlesticks(ax, candles(pd.to_datetime([]))) == ([], [])


@pytest.mark.parametrize("tz", [None, "America/New_York"])
@pytest.mark.parametrize("freq", ["5min", "h", "D", "7D"])
def test_dates_are_labelled_whatever_the_time_frame(freq, tz):
    # Regression for #68
    price = np.arange(300.0)
    dates = pd.date_range("2022-01-03 09:30", periods=300, freq=freq, tz=tz)
    df = pd.DataFrame({"date": dates, "open": price, "high": price, "low": price, "close": price})
    fig, ax = plt.subplots(figsize=(20, 10))

    draw_candlesticks(ax, df)
    fig.canvas.draw()

    first, last = ax.get_xlim()
    assert 4 <= sum(first <= tick <= last for tick in ax.get_xticks()) <= 16
