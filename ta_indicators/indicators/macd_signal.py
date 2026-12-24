#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from .ema import ema_values
from .macd import macd_values


@series_in_series_out
def macd_signal(src: Array, slow: int = 25, fast: int = 13, signal: int = 9) -> Array:
    """MACD signal line: an EMA of the MACD line.

    Args:
        src: Prices, as a Series or an array.
        slow: Periods of the slow EMA in ``macd``.
        fast: Periods of the fast EMA in ``macd``.
        signal: Periods of the EMA of the MACD line.

    Returns:
        The signal line, a Series on the index of ``src`` for Series input. The
        first value is 0, and no later values are held back for a warm-up. See ``ema``
        for how ``NaN`` is handled.

    Raises:
        ValueError: ``slow``, ``fast`` or ``signal`` is less than 1.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import macd_signal
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> macd_signal(s, slow=4, fast=2, signal=3).round(4).tolist()
        [0.0, 0.1333, 0.4578, 0.4339, 0.5968, 1.0119]
    """

    return ema_values(macd_values(src, slow=slow, fast=fast), n=signal)  # type: ignore[return-value]
