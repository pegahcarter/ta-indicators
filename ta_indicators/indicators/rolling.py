#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import absolute_import, annotations, division, print_function, unicode_literals

from typing import Literal, Optional
from ta_indicators._typing import Array

from ta_indicators.wrappers import _without_float_warnings, _has_nan, series_in_series_out

import numpy as np


@series_in_series_out
@_without_float_warnings
def rolling(
    src: Array,
    n: int = 2,
    fn: Optional[Literal["sum", "mean", "max", "min"]] = None,
    axis: int = 1,
) -> Array:
    """Rolling sum, mean, max or min over windows of ``n`` periods.

    Args:
        src: Values, as a Series or an array.
        n: Window length, at least 1.
        fn: ``"sum"``, ``"mean"``, ``"max"`` or ``"min"``.
        axis: Unused, kept for compatibility.

    Returns:
        The rolling values, a Series on the index of ``src`` for Series input. The
        first ``n - 1`` values, which have no full window, are ``NaN``, and so is every
        window that holds a ``NaN``.

    Raises:
        ValueError: ``src`` is empty, ``n`` is less than 1, or ``fn`` is not one of
            the four names.

    Example:
        >>> import pandas as pd
        >>> from ta_indicators.indicators import rolling
        >>> s = pd.Series([1.0, 2.0, 4.0, 3.0, 5.0, 8.0])
        >>> rolling(s, n=3, fn="max").tolist()
        [nan, nan, 4.0, 4.0, 5.0, 8.0]
    """

    if len(src) == 0:
        raise ValueError("`src` is length 0")
    if n < 1:
        raise ValueError("`n` must be at least 1")
    src = np.asarray(src, dtype=float)  # type: ignore[assignment]
    if fn == "sum":
        return _rolling_sum(src, n)  # type: ignore[return-value]
    elif fn == "mean":
        return _rolling_sum(src, n) / n  # type: ignore[return-value]
    elif fn == "max":
        return _rolling_extreme(src, n, np.maximum)
    elif fn == "min":
        return _rolling_extreme(src, n, np.minimum)
    else:
        raise ValueError('Enter "sum", "max", "min", or "mean" as fn argument')


def _rolling_sum(src, n):
    if _has_nan(src):
        # A NaN would stay in the cumulative sum, so sum without it and then mark the
        # windows that hold one
        missing = np.isnan(src)
        _rolling = _rolling_sum(np.where(missing, 0.0, src), n)
        _rolling[_rolling_sum(missing.astype(float), n) > 0] = np.nan
        return _rolling

    _rolling = src.cumsum()
    _rolling[n:] = _rolling[n:] - _rolling[:-n]
    _rolling[: n - 1] = np.nan
    return _rolling


def _rolling_extreme(src, n, op):
    """ Rolling `op` (np.maximum or np.minimum) in O(len(src)), after van Herk and
    Gil-Werman.  With src cut into blocks of n, the window [s, s + n - 1] is the end
    of s's block followed by the start of the next one (or is exactly one block), so
    its extreme is op(suffix extreme of s's block from s, prefix extreme of the last
    element's block up to that element). """

    N = len(src)
    _rolling = np.full(N, np.nan)
    if n > N:
        return _rolling
    full = N // n
    end = full * n
    # Accumulating down the columns of the transposed view steps every block at once
    blocks = src[:end].reshape(full, n).T
    prefix = np.empty_like(src)
    op.accumulate(blocks, axis=0, out=prefix[:end].reshape(full, n).T)
    op.accumulate(src[end:], out=prefix[end:])
    # Windows start at or before N - n < end, so only whole blocks need suffixes
    suffix = np.empty_like(src[:end])
    op.accumulate(blocks[::-1], axis=0, out=suffix.reshape(full, n).T[::-1])
    op(suffix[: N - n + 1], prefix[n - 1 :], out=_rolling[n - 1 :])
    return _rolling
