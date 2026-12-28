# TA-Indicators 1.1.1

Technical analysis indicators and charts for OHLCV data, written in NumPy.

[![tests](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml/badge.svg)](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![Python versions](https://img.shields.io/pypi/pyversions/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![License: MIT](https://img.shields.io/github/license/pegahcarter/ta-indicators)](https://github.com/pegahcarter/ta-indicators/blob/master/LICENSE)
[![Stars](https://img.shields.io/github/stars/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/stargazers)
[![Forks](https://img.shields.io/github/forks/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/network/members)

![Bollinger Bands on BTC candles](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/bollinger.PNG)

## Install

```bash
pip install ta-indicators
```

The package is `ta-indicators` on PyPI and is imported as `ta_indicators`. It needs Python
3.9 or later and installs pandas, numpy and matplotlib with it. Releases before 1.0.0 were
published as `TAcharts` and imported as `TAcharts`.

## Quick start

```python
from ta_indicators.utils.ohlcv import OHLCV
from ta_indicators.indicators import sma, rsi, macd

df = OHLCV().btc  # 1-hour BTC candles

df["sma20"] = sma(df["close"], n=20)
df["rsi14"] = rsi(df["close"], n=14)
df["macd"] = macd(df["close"])

df[["date", "close", "sma20", "rsi14", "macd"]].tail(3)
```

|      | date                | close   | sma20   | rsi14 | macd  |
|------|---------------------|--------:|--------:|------:|------:|
| 7937 | 2019:11:28 21:00:00 | 7488.05 | 7504.84 | 51.49 | 10.00 |
| 7938 | 2019:11:28 22:00:00 | 7472.41 | 7502.91 | 49.86 |  8.19 |
| 7939 | 2019:11:28 23:00:00 | 7461.79 | 7500.57 | 48.73 |  5.96 |

A `pd.Series` in gives a `pd.Series` on the same index, and an array gives an array,
so the results line up with `df` whatever its index. Rows before the first full window
are `NaN`. `cmf` takes the DataFrame and
returns a `pd.Series` on its index.

`OHLCV` provides sample data. `OHLCV().btc` holds 1-hour candles from 2019:01:01 00:00:00
to 2019:11:28 23:00:00 and ships with the package. The other coins (`eth`, `ethusd`,
`xrp`, `ltc`, `eos` and `ada`) are each downloaded when first read and cached in
`~/.cache/ta_indicators/ohlcv` (or `$XDG_CACHE_HOME/ta_indicators/ohlcv`).

## Your own data

The indicators take a column, and the charts take a DataFrame with `date`, `open`, `high`,
`low`, `close` and `volume` columns, in any letter case. These examples fetch candles, add
an indicator and save a chart:

* [exchange_candles.py](https://github.com/pegahcarter/ta-indicators/blob/master/examples/exchange_candles.py):
  hourly candles from a crypto exchange, with `ccxt`
* [yahoo_finance.py](https://github.com/pegahcarter/ta-indicators/blob/master/examples/yahoo_finance.py):
  daily stock candles, with `yfinance`

## Charts

`Bollinger`, `Ichimoku` and `Renko` draw charts from a DataFrame with `date`, `open`,
`high`, `low`, `close` and `volume` columns. These examples use the `df` from the quick
start, with `interval=24` to group every 24 of its candles into one.

### Bollinger Bands

This is the chart at the top of the page.

```python
from ta_indicators.indicators.bollinger import Bollinger

b = Bollinger(df.tail(24 * 120), interval=24)  # the last 120 grouped candles
b.build(n=20, ndev=2)

b.plot()
```

`plot()` opens the chart and returns its matplotlib axes. To change or save any of the
three charts first, use `plot(show=False)`:

```python
ax = b.plot(show=False)
ax.set_ylabel("BTC price ($)")
ax.figure.savefig("bollinger.png")
```

### Ichimoku

```python
from ta_indicators.indicators.ichimoku import Ichimoku

i = Ichimoku(df, interval=24)
i.build(20, 60, 120, 30)

i.plot()
```

![ichimoku](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/ichimoku.PNG)

### Renko

```python
from ta_indicators.indicators.renko import Renko

r = Renko(df, interval=24)
r.set_brick_size(auto=True, atr_interval=2)
r.build()

r.plot()
```

![renko](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/renko.PNG)

## Methods

### Indicators With Chart Functionality
* `Bollinger(df=None, filename=None, interval=None)`: Bollinger Bands
* `Ichimoku(df=None, filename=None, interval=None)`: Ichimoku Cloud
* `Renko(df=None, filename=None, interval=None)`: Renko Chart

Each takes a DataFrame `df` or a CSV `filename` relative to the working directory.
With neither, it loads the 1-hour BTC data that `OHLCV` provides. `interval` groups
that many candles into one.

### Indicators Without Chart Functionality
* `atr(high, low, close, n=14)`: average true range of candles, with Wilder smoothing
* `cmf(df, n=20)`: Chaikin Money Flow of an OHLCV dataset
* `double_smooth(src, slow=25, fast=13)`: The smoothed value of two EMAs
* `ema(src, n=2)`: exponential moving average for a list of `src` across `n` periods
* `macd(src, slow=26, fast=12)`: moving average convergence/divergence of `src`
* `macd_histogram(src, slow=26, fast=12, signal=9)`: MACD line minus its signal line
* `macd_signal(src, slow=26, fast=12, signal=9)`: signal line, an EMA of the MACD line across `signal` periods
* `mmo(src, n=2)`: Murrey Math oscillator of `src`
* `roc(src, n=2)`: rate of change of `src` across `n` periods
* `rolling(src, n=2, fn=None, axis=1)`: rolling `sum`, `mean`, `max`, or `min` of `src` across `n` periods (`axis` is unused)
* `rsi(src, n=14)`: relative strength index of `src` across `n` periods
* `sdev(src, n=2)`: standard deviation across n periods
* `sma(src, n=2)`: simple moving average of `src` across `n` periods
* `td_sequential(src, n=4)`: TD sequential of `src` across `n` periods. The count is
  negative while the price is below the one `n` periods earlier
* `tsi(src, slow=25, fast=13)`: true strength indicator

### Utils
* `area_between(line1, line2)`: find the area between line1 and line2
* `crossover(x1, x2)`: find all instances of intersections between two lines
* `draw_candlesticks(ax, df)`: add candlestick visuals to a matplotlib chart
* `fill_values(averages, interval)`: Fill missing values with evenly spaced samples,
  `interval` per gap between averages.
  * Example: You're using 15-min candlestick data to find the 1-hour moving average
  and want a value at every 15-min mark, and not every 1-hour mark.
* `group_candles(df, n=4)`: combine candles so instead of needing a different
  dataset for each time interval, you can form time intervals using more precise
  data.  Trailing candles that do not fill a group are dropped.
  * Example: you have 15-min candlestick data but want to test a strategy based
  on 1-hour candlestick data (`n=4`).
* `intersection(a0, a1, b0, b1)`: find the intersection coordinates between vector
  A and vector B
* `parse_dates(dates)`: convert dates to datetimes, accepting the `YYYY:MM:DD HH:MM:SS`
  format of the bundled OHLCV CSVs

### Wrappers

`ta_indicators.wrappers` has three decorators for writing your own indicators:
`args_to_dtype`, `pd_series_to_np_array` and `series_in_series_out`. They convert what a
function is given or what it returns. See the
[wrapper reference](https://github.com/pegahcarter/ta-indicators/blob/master/docs/wrappers.md).

## Benchmarks

Most indicators are written in numpy; `sdev` calls pandas. Of `sma`, `rolling`, `ema`,
`sdev`, `atr`, `roc`, `rsi` and `macd`, all but `ema` and `sdev` are faster than their pandas
equivalents on the bundled 7,940 rows, where `ema` is within 5% of pandas. At 1,000,000
rows all but `sdev` are faster, and `sdev` matches pandas. See the
[times, charts and analysis](https://github.com/pegahcarter/ta-indicators/blob/master/docs/benchmarks.md).

## Questions and bugs

Open an [issue](https://github.com/pegahcarter/ta-indicators/issues).

## Contributing

See [CONTRIBUTING.md](https://github.com/pegahcarter/ta-indicators/blob/master/CONTRIBUTING.md)
for how to set up, run the tests, add an indicator and write commits and pull requests.

By Carter Carlson, with contributions from [@juanfrcaliz](https://github.com/juanfrcaliz),
[@rnarciso](https://github.com/rnarciso) and [@t3ch9](https://github.com/t3ch9).
