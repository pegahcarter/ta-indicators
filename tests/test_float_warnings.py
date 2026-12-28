import subprocess
import sys

import numpy as np
import pandas as pd
import pytest
from conftest import ROOT
from test_return_types import SINGLE

from ta_indicators.indicators import Renko, atr, cmf
from ta_indicators.utils import area_between, intersection


def candles(price):
    return pd.DataFrame({
        "date": pd.date_range("2020", periods=len(price)),
        "open": price, "high": price + 1, "low": price - 1, "close": price, "volume": 0.0,
    })


def renko(price):
    r = Renko(candles(price))
    r.set_brick_size(1.0)
    return r.build()


CALLS = {
    **SINGLE,
    "area_between": lambda price: area_between(price, np.ones(len(price))),
    "atr": lambda price: atr(price + 1, price - 1, price, n=5),
    "cmf": lambda price: cmf(candles(price), n=5),
    "intersection": lambda price: intersection(price[0], price[1], price[0], price[1]),
    "renko": renko,
}
WALK = 100 + np.random.default_rng(0).normal(size=60).cumsum()
PRICES = {
    "flat": np.ones(60),
    "zeros": np.zeros(60),
    "with a zero": np.where(np.arange(60) == 30, 0.0, WALK),
    "with nan": np.where(np.arange(60) == 30, np.nan, WALK),
    "with inf": np.where(np.arange(60) % 20 == 5, np.inf, WALK),
}


def test_import_leaves_the_numpy_settings_alone():
    # Regression for #64. A new process, because this one has imported the package
    code = (
        "import numpy as np; before = np.geterr(); import ta_indicators; "
        "assert np.geterr() == before, np.geterr()"
    )

    subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)


@pytest.mark.parametrize("name", sorted(CALLS))
@pytest.mark.parametrize("price", sorted(PRICES))
def test_no_float_error_reaches_the_caller(name, price):
    if name == "renko" and price in ("with nan", "with inf"):
        pytest.skip("Renko needs finite prices")

    with np.errstate(divide="raise", invalid="raise"):
        before = np.geterr()
        CALLS[name](PRICES[price])

        assert np.geterr() == before
