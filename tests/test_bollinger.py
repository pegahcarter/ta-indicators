import matplotlib.pyplot as plt
import numpy as np

from ta_indicators.indicators.bollinger import Bollinger


def test_build_matches_pandas_rolling(btc):
    n, ndev = 20, 2
    b = Bollinger(btc.copy())
    bands = b.build(n=n, ndev=ndev)

    mean = btc["close"].rolling(n).mean()
    std = btc["close"].rolling(n).std()

    assert np.allclose(bands["sma"][n - 1 :], mean[n - 1 :])
    assert np.allclose(bands["h_band"][n - 1 :], (mean + ndev * std)[n - 1 :])
    assert np.allclose(bands["l_band"][n - 1 :], (mean - ndev * std)[n - 1 :])


def test_readme_example_plots(btc):
    b = Bollinger(btc)
    b.build(n=20, ndev=2)
    b.plot()


def test_legend_names_the_average_and_the_bands_once(btc):
    b = Bollinger(btc.tail(100))
    b.build(n=20, ndev=2.5)
    b.plot()

    legend = plt.gca().get_legend()
    assert [text.get_text() for text in legend.get_texts()] == [
        "20-period moving average",
        "±2.5 standard deviations",
    ]
    average, band = legend.get_lines()
    assert (average.get_color(), band.get_color()) == ("orange", "blue")
