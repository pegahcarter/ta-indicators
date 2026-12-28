#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from ta_indicators._typing import Array

from ta_indicators.wrappers import _without_float_warnings, series_in_series_out

import numpy as np


@series_in_series_out
@_without_float_warnings
def roc(src: Array, n: int = 2) -> Array:
    """Rate of change: the change over ``n`` periods as a fraction of the earlier price.

    Args:
        src: Prices, as a Series or an array.
        n: Number of periods.

    Returns:
        ``(price - price n periods ago) / price n periods ago``, as a fraction and not
        a percentage, in a Series on the index of ``src`` for Series input. The first
        ``n`` values, which have no earlier price, are ``NaN``.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import roc
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> roc(s, n=2).round(4).tolist()
        [nan, nan, 3.0, 0.5, 0.25, 1.6667]
    """

    src = np.asarray(src, dtype=float)  # type: ignore[assignment]
    _roc = np.empty(len(src))
    _roc[:n] = np.nan
    np.subtract(src[n:], src[:-n], out=_roc[n:])
    np.divide(_roc[n:], src[:-n], out=_roc[n:])

    return _roc  # type: ignore[return-value]
