import os

from conftest import ROOT

import ta_indicators as ta


def public_modules(package):
    names = os.listdir(os.path.join(ROOT, "ta_indicators", package))
    return {name[:-3] for name in names if name.endswith(".py") and not name.startswith("_")}


def test_every_indicator_can_be_used_from_the_top_level():
    for name in public_modules("indicators"):
        # A chart's module is the lowercase name of its class
        name = name.capitalize() if name in ("bollinger", "ichimoku", "renko") else name

        assert getattr(ta, name) is getattr(ta.indicators, name)
        assert callable(getattr(ta, name)) and name in ta.__all__


def test_every_util_can_be_used_from_the_top_level():
    for name in public_modules("utils") - {"demo_df", "load_df", "ohlcv"}:
        assert getattr(ta, name) is getattr(ta.utils, name)
        assert callable(getattr(ta, name)) and name in ta.__all__


def test_all_lists_only_names_that_exist():
    assert [name for name in ta.__all__ if not hasattr(ta, name)] == []
