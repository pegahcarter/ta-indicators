#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib import colors as mcolors
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.dates import AutoDateLocator, ConciseDateFormatter, date2num

from .parse_dates import parse_dates

def _body_width(dates: pd.Series) -> float:
    """ 0.8 of the median gap between candles in days, or 0.8 days with no gap to measure """

    gaps = np.diff(np.unique(date2num(dates)))
    return 0.8 * float(np.median(gaps)) if len(gaps) else 0.8


def _label_dates(ax: Axes, dates: pd.Series) -> None:
    """ Label the x axis at intervals that suit its range, in the time zone of `dates` """

    locator = AutoDateLocator(tz=dates.dt.tz)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(ConciseDateFormatter(locator, tz=dates.dt.tz))


def draw_candlesticks(ax: Axes, df: pd.DataFrame) -> Tuple[List[Line2D], List[Rectangle]]:
    """Draw candlesticks on a matplotlib axes.

    Each candle is a wick from low to high and a body from open to close, green when
    the close is at or above the open and red otherwise. A body is 0.8 times as wide as
    the median gap between dates. The x axis is labelled with dates or times to suit its
    range. Rows with a missing value are skipped, and ``df`` is not modified.

    Args:
        ax: The axes to draw on.
        df: Candles with ``date``, ``open``, ``high``, ``low`` and ``close`` columns.
            Dates are read by ``parse_dates``.

    Returns:
        The wicks and the bodies that were added, one of each per candle.
    """

    df = df[["date", "open", "high", "low", "close"]].dropna()
    df['date'] = parse_dates(df['date'])
    width = _body_width(df['date'])

    lines = []
    patches = []

    for i, (date, _open, high, low, close) in df.iterrows():
        date = date2num(date)
        if close >= _open:
            color = "g"
            lower = _open
            height = close - _open
        else:
            color = "r"
            lower = close
            height = _open - close

        vline = Line2D(
            xdata=(date, date),
            ydata=(low, high),
            color=color,
            linewidth=0.5,
            antialiased=True,
        )

        rect = Rectangle(
            xy=(date - width / 2, lower),
            width=width,
            height=height,
            facecolor=color,
            edgecolor=color,
            alpha=1.0,
        )

        lines.append(vline)
        ax.add_line(vline)
        patches.append(rect)
        ax.add_patch(rect)

    _label_dates(ax, df['date'])
    ax.autoscale_view()
    return lines, patches
