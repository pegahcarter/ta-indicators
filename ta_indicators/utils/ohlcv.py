#!/usr/bin/env python
# -*- coding: utf-8; py-indent-offset:4 -*-
from __future__ import annotations

import os
from functools import cached_property
from typing import Optional, Sequence

import pandas as pd

DOWNLOAD_URL = "https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/ohlcv"
COINS = ["btc", "eth", "ethusd", "xrp", "ltc", "eos", "ada"]
# Sample CSVs that ship with the package
PACKAGED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
# A user cache directory, since the installed package directory may be read-only
BASEPATH = os.path.join(
    os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"),
    "ta_indicators",
    "ohlcv",
)


def load_ohlcv(coin: str, usecols: Optional[Sequence[str]] = None) -> pd.DataFrame:
    """Return the 1-hour OHLCV data for ``coin``, downloading it on first use.

    ``btc`` ships with the package and is never downloaded. Any other CSV is cached in
    ``~/.cache/ta_indicators/ohlcv``, or in ``$XDG_CACHE_HOME/ta_indicators/ohlcv`` if
    that variable is set. An interrupted download is not cached.

    Args:
        coin: One of ``btc``, ``eth``, ``ethusd``, ``xrp``, ``ltc``, ``eos`` or ``ada``.
        usecols: Columns to read. ``None`` reads all of them.

    Returns:
        The candles with ``date`` (a string such as ``2019:01:01 00:00:00``), ``open``,
        ``high``, ``low``, ``close`` and ``volume`` columns.
    """

    path = os.path.join(PACKAGED, f"{coin}.csv")
    if not os.path.isfile(path):
        path = os.path.join(BASEPATH, f"{coin}.csv")
    if not os.path.isfile(path):
        os.makedirs(BASEPATH, exist_ok=True)
        # Download to a temporary file so an interrupted fetch is not cached
        tmp_path = f"{path}.part"
        pd.read_csv(f"{DOWNLOAD_URL}/{coin}.csv").to_csv(tmp_path, index=False)
        os.replace(tmp_path, path)

    return pd.read_csv(path, usecols=usecols)  # type: ignore[arg-type]


def _on_first_read(coin: str) -> cached_property[pd.DataFrame]:
    return cached_property(lambda ohlcv: load_ohlcv(coin, usecols=ohlcv._usecols))


class OHLCV:
    """1-hour OHLCV data for every coin in ``COINS``, one DataFrame attribute per coin.

    A coin is loaded when its attribute is first read, which downloads its CSV if it is
    neither in the package nor cached yet. ``btc`` is in the package.

    Args:
        usecols: Columns to read. ``None`` reads all of them.

    Example:
        >>> from ta_indicators.utils.ohlcv import OHLCV
        >>> len(OHLCV().btc)
        7940
    """

    btc = _on_first_read("btc")
    eth = _on_first_read("eth")
    ethusd = _on_first_read("ethusd")
    xrp = _on_first_read("xrp")
    ltc = _on_first_read("ltc")
    eos = _on_first_read("eos")
    ada = _on_first_read("ada")

    def __init__(self, usecols: Optional[Sequence[str]] = None) -> None:
        self._usecols = usecols
