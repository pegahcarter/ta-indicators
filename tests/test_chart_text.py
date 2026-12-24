import matplotlib
import matplotlib.pyplot as plt
import pytest

from ta_indicators.indicators import Bollinger, Ichimoku, Renko


def bollinger(df):
    b = Bollinger(df)
    b.build()
    b.plot()


def ichimoku(df):
    i = Ichimoku(df)
    i.build(9, 26, 52, 26)
    i.plot()


def renko(df):
    r = Renko(df)
    r.set_brick_size()
    r.build()
    r.plot()


@pytest.mark.parametrize("draw", [bollinger, ichimoku, renko])
def test_first_chart_has_the_same_text_sizes_as_later_ones(draw, btc):
    def sizes():
        draw(btc.tail(100))
        ax = plt.gca()
        texts = [ax.yaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]
        return {text.get_fontsize() for text in texts}

    with matplotlib.rc_context():
        plt.rcdefaults()
        assert sizes() == sizes()
