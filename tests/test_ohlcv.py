import os

import pandas as pd
from conftest import ROOT

from ta_indicators.indicators.renko import Renko
from ta_indicators.utils import ohlcv
from ta_indicators.utils.demo_df import demo_df
from ta_indicators.utils.ohlcv import OHLCV


def test_issue_17_loads_every_coin_and_downloads_all_but_btc(cache, btc):
    data = OHLCV()

    pd.testing.assert_frame_equal(data.btc, btc)
    for coin in ohlcv.COINS:
        assert not getattr(data, coin).empty
        assert (cache / f"{coin}.csv").is_file() == (coin != "btc")
    assert not list(cache.glob("*.part"))


def test_reads_from_cache_after_first_download(cache, monkeypatch):
    OHLCV().eth
    monkeypatch.setattr(ohlcv, "DOWNLOAD_URL", "/nonexistent")

    assert not OHLCV().eth.empty


def test_usecols(cache):
    data = OHLCV(usecols=["date", "close"])

    assert list(data.btc.columns) == ["date", "close"]


def test_demo_df_and_renko_default_to_btc(cache, btc):
    pd.testing.assert_frame_equal(demo_df(), btc)

    r = Renko()
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()
    assert not cache.exists()


def test_a_coin_is_loaded_once_and_only_when_read(cache):
    # Regression for #63
    data = OHLCV()
    assert not cache.exists()

    eth = data.eth

    assert [p.name for p in cache.iterdir()] == ["eth.csv"]
    assert data.eth is eth


def test_packaged_btc_is_the_same_file_as_the_published_one():
    # Releases up to 1.1.0 download ohlcv/btc.csv from master, so both files stay
    with open(os.path.join(ROOT, "ohlcv", "btc.csv"), "rb") as published:
        with open(os.path.join(ohlcv.PACKAGED, "btc.csv"), "rb") as packaged:
            assert packaged.read() == published.read()
