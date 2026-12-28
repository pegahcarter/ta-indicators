#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import _without_float_warnings, series_in_series_out

from .sma import sma

import numpy as np


@series_in_series_out
@_without_float_warnings
def atr(high: Array, low: Array, close: Array, n: int = 14) -> Array:
    """Average true range: the simple moving average of the true range.

    The true range of a candle is the largest of ``high - low``,
    ``|high - previous close|`` and ``|low - previous close|``. The first candle has
    no previous close, so its true range is ``high - low``.

    Args:
        high: Candle highs.
        low: Candle lows.
        close: Candle closes. ``high``, ``low`` and ``close`` are all Series or all
            arrays of the same length.
        n: Number of candles averaged.

    Returns:
        The average true range, a Series on the index of ``high`` for Series input.
        The first ``n - 1`` values, which have no full window, are ``NaN``.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import atr
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> atr(s + 1, s - 1, s, n=2).tolist()
        [nan, 2.0, 2.5, 2.5, 2.5, 3.5]
    """

    # As arrays, so nothing below aligns on an index
    high, low, close = (np.asarray(x, dtype=float) for x in (high, low, close))  # type: ignore[assignment]

    # The first candle has no previous close; using its own close makes its
    # true range high - low
    prev_close = np.insert(close[:-1], 0, close[0])
    # True range is largest of the following:
    #   a. Current high - current low
    #   b. Absolute value of current high - previous close
    #   c. Absolute value of current low - previous close
    true_range = np.maximum.reduce(
        [high - low, np.abs(high - prev_close), np.abs(low - prev_close)]
    )

    _atr = sma(true_range, n)

    return _atr
