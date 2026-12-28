#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import series_in_series_out

from .rolling import rolling

import numpy as np


@series_in_series_out
def sma(src: Array, n: int = 2) -> Array:
    """Simple moving average over ``n`` periods.

    Args:
        src: Prices, as a Series or an array.
        n: Window length.

    Returns:
        The average, a Series on the index of ``src`` for Series input. The first
        ``n - 1`` values, which have no full window, are ``NaN``, and so is every
        average over a ``NaN``.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import sma
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> sma(s, n=3).round(4).tolist()
        [nan, nan, 2.3333, 3.0, 4.0, 5.3333]
    """

    summed = rolling(np.asarray(src), fn="sum", n=n)
    _sma = summed / n

    return _sma
