#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import _has_nan, _without_float_warnings, series_in_series_out

from ._ewm import _ewm

import numpy as np


@series_in_series_out
@_without_float_warnings
def atr(high: Array, low: Array, close: Array, n: int = 14) -> Array:
    """Average true range with Wilder smoothing.

    The true range of a candle is the largest of ``high - low``,
    ``|high - previous close|`` and ``|low - previous close|``. The average starts as the
    mean of the first ``n`` true ranges and is then smoothed with ``alpha = 1 / n``. The
    first candle has no previous close, so it is left out.

    Args:
        high: Candle highs.
        low: Candle lows.
        close: Candle closes. ``high``, ``low`` and ``close`` are all Series or all
            arrays of the same length.
        n: Number of periods, at least 1.

    Returns:
        The average true range, a Series on the index of ``high`` for Series input.
        The first ``n`` values, which have fewer than ``n`` true ranges, are ``NaN``. So
        is a candle whose true range is ``NaN``, and the average carries on after it.

    Raises:
        ValueError: ``n`` is less than 1.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import atr
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> atr(s + 1, s - 1, s, n=2).tolist()
        [nan, nan, 2.5, 2.25, 2.625, 3.3125]
    """

    if n < 1:
        raise ValueError("`n` must be at least 1")
    # As arrays, so nothing below aligns on an index
    high, low, close = (np.asarray(x, dtype=float) for x in (high, low, close))  # type: ignore[assignment]

    # With high >= low, this is the largest of the three ranges in the docstring
    prev_close = close[:-1]
    true_range = np.maximum(high[1:], prev_close) - np.minimum(low[1:], prev_close)

    known = ~np.isnan(true_range) if _has_nan(true_range) else slice(None)
    true_range = true_range[known]
    smoothed = np.full(len(true_range), np.nan)
    if len(true_range) >= n:
        smoothed[n - 1] = true_range[:n].mean()
        smoothed[n:] = _ewm(true_range[n:], 1 / n, smoothed[n - 1])

    _atr = np.full(len(high), np.nan)
    _atr[1:][known] = smoothed

    return _atr  # type: ignore[return-value]
