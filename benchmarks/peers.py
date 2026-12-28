#!/usr/bin/env python
"""Time ta_indicators against TA-Lib, ta and pandas-ta-classic.

Run from the repository root:

    pip install TA-Lib ta pandas-ta-classic
    python benchmarks/peers.py

Every library gets the same Series and periods, and each time is the best of --repeat
timeit runs. pandas-ta-classic runs its own Python code (talib=False), because it calls
TA-Lib when that is installed.
"""
import argparse
import importlib.metadata
import os
import sys
import timeit
import warnings

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas_ta_classic as pta
import talib
from benchmark import dataset_label, fmt, load_btc, machine, synthetic
from ta.momentum import ROCIndicator, RSIIndicator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import AverageTrueRange

import ta_indicators

PACKAGES = ["ta-indicators", "ta", "pandas-ta-classic", "TA-Lib"]


def cases(df):
    """name: one call per package, in the order of PACKAGES"""
    h, l, c = df["high"], df["low"], df["close"]
    return {
        "sma": (lambda: ta_indicators.sma(c, 20), lambda: SMAIndicator(c, 20).sma_indicator(),
                lambda: pta.sma(c, 20, talib=False), lambda: talib.SMA(c, 20)),
        "ema": (lambda: ta_indicators.ema(c, 20), lambda: EMAIndicator(c, 20).ema_indicator(),
                lambda: pta.ema(c, 20, talib=False), lambda: talib.EMA(c, 20)),
        "rsi": (lambda: ta_indicators.rsi(c, 14), lambda: RSIIndicator(c, 14).rsi(),
                lambda: pta.rsi(c, 14, talib=False), lambda: talib.RSI(c, 14)),
        "atr": (lambda: ta_indicators.atr(h, l, c, 14),
                lambda: AverageTrueRange(h, l, c, 14).average_true_range(),
                lambda: pta.atr(h, l, c, 14, talib=False), lambda: talib.ATR(h, l, c, 14)),
        "roc": (lambda: ta_indicators.roc(c, 10), lambda: ROCIndicator(c, 10).roc(),
                lambda: pta.roc(c, 10, talib=False), lambda: talib.ROC(c, 10)),
        # The line, the signal line and the histogram
        "macd": (lambda: (ta_indicators.macd(c), ta_indicators.macd_signal(c), ta_indicators.macd_histogram(c)),
                 lambda: (lambda m: (m.macd(), m.macd_signal(), m.macd_diff()))(MACD(c)),
                 lambda: pta.macd(c, talib=False), lambda: talib.MACD(c)),
    }


def best_time(fn, repeat):
    timer = timeit.Timer(fn)
    number, _ = timer.autorange()
    return min(timer.repeat(repeat, number)) / number


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()
    warnings.simplefilter("ignore")

    print(machine())
    print(", ".join(f"{name} {importlib.metadata.version(name)}" for name in PACKAGES[1:]))
    for name, df in (("btc.csv", load_btc()), (None, synthetic(args.rows))):
        print(f"\n{dataset_label(name, df)}, best time per call:\n")
        print("| function | " + " | ".join(PACKAGES) + " |")
        print("|---|" + "---:|" * len(PACKAGES))
        for case, calls in cases(df).items():
            print(f"| {case} | " + " | ".join(fmt(best_time(fn, args.repeat)) for fn in calls) + " |")


if __name__ == "__main__":
    main()
