import matplotlib
import matplotlib.pyplot as plt
import pytest

from ta_indicators.indicators import Bollinger, Ichimoku, Renko


def bollinger(df, **kwargs):
    b = Bollinger(df)
    b.build()
    return b.plot(**kwargs)


def ichimoku(df, **kwargs):
    i = Ichimoku(df)
    i.build(9, 26, 52, 26)
    return i.plot(**kwargs)


def renko(df, **kwargs):
    r = Renko(df)
    r.set_brick_size()
    r.build()
    return r.plot(**kwargs)


CHARTS = pytest.mark.parametrize("draw", [bollinger, ichimoku, renko])


@CHARTS
def test_first_chart_has_the_same_text_sizes_as_later_ones(draw, btc):
    def sizes():
        draw(btc.tail(100))
        ax = plt.gca()
        texts = [ax.yaxis.label, *ax.get_xticklabels(), *ax.get_yticklabels()]
        return {text.get_fontsize() for text in texts}

    with matplotlib.rc_context():
        plt.rcdefaults()
        assert sizes() == sizes()


@CHARTS
def test_plot_returns_axes_that_can_be_saved(draw, btc, tmp_path):
    ax = draw(btc.tail(100), show=False)
    ax.set_ylabel("ETH price (EUR)")
    ax.figure.savefig(tmp_path / "chart.png")

    assert (tmp_path / "chart.png").stat().st_size > 0


@CHARTS
def test_plot_opens_the_chart_unless_told_not_to(draw, btc, monkeypatch):
    shown = []
    monkeypatch.setattr(plt, "show", lambda: shown.append(True))

    draw(btc.tail(100), show=False)
    assert not shown
    draw(btc.tail(100))
    assert shown == [True]


@CHARTS
def test_the_price_label_does_not_name_a_coin_or_currency(draw, btc):
    assert draw(btc.tail(100)).get_ylabel() == "Price"
