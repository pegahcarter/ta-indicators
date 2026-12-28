# TA-Indicators 1.2.0

Optimized technical analysis for Python: indicators, charts and sample data in one install.

[![tests](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml/badge.svg)](https://github.com/pegahcarter/ta-indicators/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![Python versions](https://img.shields.io/pypi/pyversions/ta-indicators)](https://pypi.org/project/ta-indicators/)
[![License: MIT](https://img.shields.io/github/license/pegahcarter/ta-indicators)](https://github.com/pegahcarter/ta-indicators/blob/master/LICENSE)
[![Stars](https://img.shields.io/github/stars/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/stargazers)
[![Forks](https://img.shields.io/github/forks/pegahcarter/ta-indicators?style=flat)](https://github.com/pegahcarter/ta-indicators/network/members)

![Bollinger Bands on BTC candles](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/bollinger.PNG)

* **Fast.** Usually faster than the two similar pure Python packages, `ta` and
  `pandas-ta-classic` ([times](#benchmarks)).
* **Checked.** The tests compare it with [TA-Lib](https://github.com/TA-Lib/ta-lib-python)
  ([matches](#compared-with-ta-lib)).
* **Useful on its own.** Indicators, Bollinger, Ichimoku and Renko charts, candle grouping
  and BTC sample data, with nothing to compile.

## Install

```bash
pip install ta-indicators
```

The package is `ta-indicators` on PyPI and is imported as `ta_indicators`. It needs Python
3.9 or later and installs pandas, numpy and matplotlib with it. Releases before 1.0.0 were
published as `TAcharts` and imported as `TAcharts`.

## Quick start

```python
import ta_indicators as ta

df = ta.OHLCV().btc  # 1-hour BTC candles

df["sma20"] = ta.sma(df["close"], n=20)
df["rsi14"] = ta.rsi(df["close"])
df["macd"] = ta.macd(df["close"])

df[["date", "close", "sma20", "rsi14", "macd"]].tail(3)
```

|      | date                | close   | sma20   | rsi14 | macd  |
|------|---------------------|--------:|--------:|------:|------:|
| 7937 | 2019:11:28 21:00:00 | 7488.05 | 7504.84 | 51.49 | 11.06 |
| 7938 | 2019:11:28 22:00:00 | 7472.41 | 7502.91 | 49.86 |  9.06 |
| 7939 | 2019:11:28 23:00:00 | 7461.79 | 7500.57 | 48.73 |  6.55 |

A `pd.Series` in gives a `pd.Series` on the same index, and an array gives an array,
so the results line up with `df` whatever its index. Rows before the first full window
are `NaN`. `cmf` takes the DataFrame and returns a `pd.Series` on its index.

For all three MACD lines, this computes the first one only once:

```python
line = ta.macd(df["close"])
signal = ta.ema(line, n=9)
histogram = line - signal
```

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
b = ta.Bollinger(df.tail(24 * 120), interval=24)  # the last 120 grouped candles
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
i = ta.Ichimoku(df, interval=24)
i.build(20, 60, 120, 30)

i.plot()
```

![ichimoku](https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/img/ichimoku.PNG)

### Renko

```python
r = ta.Renko(df, interval=24)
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

## Compared with TA-Lib

`tests/test_talib.py` compares these with values from TA-Lib 0.8.4 on the first 500 rows of
the BTC data:

| function | match |
|---|---|
| `sma`, `rsi`, `atr`, `rolling` sum, max and min | every row |
| `roc` | every row, as a fraction where TA-Lib gives a percentage |
| `sdev` | every row, once scaled: it divides by `n - 1` and TA-Lib by `n` |
| `ema`, `macd`, `macd_signal`, `macd_histogram` | within 0.0001% of the price after 150 rows |

The last row differs at first because TA-Lib starts an EMA from an average of the first `n`
prices, and `ta_indicators` from the first price.

## Benchmarks

Time per call on 100,000 rows, against two similar Python packages. Shorter bars are faster,
and each indicator has its own scale. The badge compares with the faster of the other two.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-synthetic-dark.svg">
  <img alt="Bar chart of ta-indicators, ta and pandas-ta-classic on 100,000 rows, best time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-synthetic-light.svg">
</picture>

<details>
<summary>Exact times</summary>

| | ta-indicators | `ta` | `pandas-ta-classic` |
|---|---:|---:|---:|
| SMA | 408 µs | 672 µs | 677 µs |
| EMA | 517 µs | 571 µs | 859 µs |
| RSI | 1.3 ms | 3.66 ms | 4.96 ms |
| ATR | 804 µs | 183 ms | 1.9 ms |
| ROC | 89.3 µs | 266 µs | 282 µs |
| MACD, all three lines | 4.29 ms | 1.89 ms | 58 ms |

</details>

The MACD row calls `macd`, `macd_signal` and `macd_histogram`, which each compute the line
again. The [quick start](#quick-start) shows how to compute it once.

See [all the times, charts and analysis](https://github.com/pegahcarter/ta-indicators/blob/master/docs/benchmarks.md),
which also compares each indicator with plain pandas.

## Questions and bugs

Open an [issue](https://github.com/pegahcarter/ta-indicators/issues).

## Contributing

See [CONTRIBUTING.md](https://github.com/pegahcarter/ta-indicators/blob/master/CONTRIBUTING.md)
for how to set up, run the tests, add an indicator and write commits and pull requests.

By Carter Carlson, with contributions from [@juanfrcaliz](https://github.com/juanfrcaliz),
[@rnarciso](https://github.com/rnarciso) and [@t3ch9](https://github.com/t3ch9).
