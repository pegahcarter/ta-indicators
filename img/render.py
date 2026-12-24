#!/usr/bin/env python
"""Draw the chart images that the README shows.

Run from the repository root:

    python img/render.py

Each function holds the README's example for that chart, so change both together.
"""
import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from ta_indicators.indicators import Bollinger, Ichimoku, Renko

IMG = os.path.dirname(os.path.abspath(__file__))
BTC = os.path.join(os.path.dirname(IMG), "ohlcv", "btc.csv")


def bollinger(df):
    b = Bollinger(df.tail(24 * 120), interval=24)
    b.build(n=20, ndev=2)
    b.plot()


def ichimoku(df):
    i = Ichimoku(df, interval=24)
    i.build(20, 60, 120, 30)
    i.plot()


def renko(df):
    r = Renko(df, interval=24)
    r.set_brick_size(auto=True, atr_interval=2)
    r.build()
    r.plot()


def main():
    plt.show = lambda: None  # plot() calls it, and it warns without a display
    df = pd.read_csv(BTC)
    for draw in (bollinger, ichimoku, renko):
        draw(df)
        plt.savefig(os.path.join(IMG, f"{draw.__name__}.PNG"), format="png")
        plt.close()


if __name__ == "__main__":
    main()
