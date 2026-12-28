# Changelog

## Unreleased

### Added

* Everything can be used from the top level, such as `import ta_indicators as ta` and
  `ta.rsi(close)`. The longer imports still work.

### Changed

* `atr` uses Wilder smoothing, as TA-Lib does, and its first `n` values are `NaN`. It was a
  simple average. `Renko` sizes its bricks from it, so `set_brick_size(auto=True)` gives a
  different size. `sma(atr(high, low, close, n=1), n)` gives the
  old average, from one row later.
* The defaults are the usual ones: 14 periods for `rsi` (it was 2), 26 and 12 for `macd`,
  `macd_signal` and `macd_histogram` (25 and 13), 20 for `cmf` (2) and 4 for
  `td_sequential` (2). Calls that pass their own periods are not affected.

### Fixed

* `ema`, `rsi`, `macd` and the functions built on them take a steady time on long series.
  NumPy spread two small steps across threads, so the same call on 1,000,000 rows could
  take several times longer from one run to the next.

## 1.1.1

### Added

* `plot` returns the matplotlib axes, and `plot(show=False)` leaves the chart closed, so you
  can change or save it. It returned `None`.

### Changed

* `sma`, `rolling`, `atr`, `mmo`, `cmf` and `roc` return `NaN` where there is no full window
  yet, as `sdev` does. They returned 0, which pulled averages down and drew lines from $0.
  Use `.fillna(0)` for the old values. `rolling` returns floats for integer input, because
  an integer array cannot hold `NaN`.
* A `NaN` in the input of those indicators gives `NaN` for the windows that hold it. In a
  Series it was read as a price of 0, and in an array it spread to every later `sma`. One
  indicator can now take the output of another, such as `sma(rsi(close, 14), 5)`.
* `td_sequential` counts are negative while the price is below the one `n` periods earlier.
  Rising and falling prices gave the same counts. Use `abs()` for the old values
  ([#62](https://github.com/pegahcarter/ta-indicators/issues/62)).
* `btc.csv` ships with the package, so `OHLCV().btc` and the default chart data work
  offline. `OHLCV` loads each other coin when its attribute is first read. It downloaded
  all seven coins (7.3 MB) when it was created, and failed if any download did
  ([#63](https://github.com/pegahcarter/ta-indicators/issues/63)).

### Fixed

* The `Bollinger` and `Ichimoku` charts label the x axis to suit its range. They had one
  label per month, so a few days of hourly candles had none between the ends
  ([#68](https://github.com/pegahcarter/ta-indicators/issues/68)).
* The charts label the price axis "Price". `Bollinger` and `Ichimoku` said "BTC price ($)"
  whatever the data was, and `Renko` said "Price ($)".
* `crossover` leaves out a position where either line is `NaN` there or just before. The
  first value of a moving average could count as a crossing.
* `rsi` seeds the average gain and loss with the means over the first `n` price changes, as
  Wilder's does. It summed `n + 1` changes and divided by `n`, which on `btc.csv` moved the
  first values of a 14-period RSI by about 2 points, fading over about 100 rows. The first
  `n` values are `NaN`. They held the RSI of the seed, which used later prices
  ([#61](https://github.com/pegahcarter/ta-indicators/issues/61)).
* `td_sequential` returns one 0 per row when the data has `n` rows or fewer. It returned
  `n + 1` values ([#66](https://github.com/pegahcarter/ta-indicators/issues/66)).
* Importing `ta_indicators` leaves NumPy's warning settings alone. It turned off divide and
  invalid-value warnings for the whole program. The indicators still give `NaN` or `inf`
  without a warning where they divide by zero, and your own code warns again
  ([#64](https://github.com/pegahcarter/ta-indicators/issues/64)).

## 1.1.0

### Added

* `macd_signal` returns the signal line of `macd`, and `macd_histogram` returns the MACD
  line minus the signal line. `macd` returns the same values as before.

### Fixed

* The legend of the `Bollinger` chart names the moving average and the bands. It showed
  the letters of "20MA" as four separate entries.
* The `Bollinger` chart draws the average from the first full window. It started at $0,
  which flattened the prices. `build` still returns 0 for those rows.
* The first chart of a session has the same text sizes as the ones after it. Its labels
  were smaller.
* The `Ichimoku` chart draws the cloud behind the candles. The cloud covered them.
* `draw_candlesticks`, which the `Bollinger` and `Ichimoku` charts use, draws a candle body
  0.8 times as wide as the median gap between dates. Every body was 0.8 days wide, so
  candles shorter than a day overlapped
  ([#56](https://github.com/pegahcarter/ta-indicators/issues/56)).
* `Ichimoku.build` drops the rows without a full window of every line. When the `tenkan` or
  `kijun` window was longer than the `senkou_b` window, the lines could start with values
  built from 0. A `tenkan` or `kijun` window longer than the data raises `AssertionError`,
  as a `senkou_b` one does ([#57](https://github.com/pegahcarter/ta-indicators/issues/57)).
* The `Renko` chart draws the first brick gray, because it has no direction. It was red, as
  if the price had fallen ([#58](https://github.com/pegahcarter/ta-indicators/issues/58)).

## 1.0.1

### Fixed

* The package description shown on PyPI said "TA Charting tool". It now says what the
  library does.

## 1.0.0

Changes since 0.0.29, the last release published on PyPI, as `TAcharts`.

### Breaking

* Every indicator returns a `pd.Series` on the input's index when given a `pd.Series`
  (or, for `cmf`, a DataFrame), and an `np.ndarray` otherwise. `cmf`, `double_smooth`,
  `ema`, `macd`, `rsi`, `sdev` and `tsi` returned arrays for a Series, and
  `td_sequential` returned a list for an array
  ([#46](https://github.com/pegahcarter/ta-indicators/issues/46)). Code that indexes the
  result by position, such as `ema(close)[0]`, needs `.iloc` or `.to_numpy()` when the
  input is a Series with a non-default index.
* `fill_values` no longer takes the undefined `end` argument and keeps the last average.
* `args_to_dtype` converts only the first positional argument (the data). Later
  positional arguments, such as window lengths, are left as they are.
* `pd_series_to_np_array` converts each `pd.Series` argument on its own.
* `apply_across` raises `ValueError` when it gets no lists.
* `OHLCV` downloads the sample CSVs on first use and caches them in
  `~/.cache/ta_indicators/ohlcv` (or `$XDG_CACHE_HOME/ta_indicators/ohlcv`). `Renko` and the
  other charts load their default data through it.
* `area_between` returns the unsigned area and splits segments at crossings.

### Added

* `series_in_series_out` wrapper, which returns a Series for a Series without filling `NaN`.
* Type hints for the public API and a `py.typed` marker. An indicator is typed to return
  the kind of array it is given, a Series for a Series and an ndarray for an ndarray,
  and mypy runs in CI.
* Docstrings for every public function and class, with examples that pytest runs.
* `CONTRIBUTING.md`.

### Changed

* `Renko.set_brick_size` raises `ValueError` when it has no brick size, which is when
  `auto=False` and no `brick_size` is given. It used to store `None`, and `build`
  failed later.

### Fixed

* `group_candles` takes `close` from the last candle of each group and keeps the final
  full group. It read the first candle of the next group and dropped the last group, so
  charts built with `interval` had the wrong close
  ([#43](https://github.com/pegahcarter/ta-indicators/issues/43)).
* `roc` divides the n-period change, not the n-th order difference.
* `rolling` keeps the first full window of a rolling sum, and `rolling` and `rsi`
  return floats for integer input.
* `atr` computes the true range with `np.maximum.reduce`.
* `ichimoku` builds its lines from rolling max and min and extends dates safely.
* `renko` builds and plots from the stored close and brick size, and truncates the
  brick gap toward zero.
* The bundled OHLCV date format (`YYYY:MM:DD HH:MM:SS`) is parsed explicitly.
* Unused imports are gone, including the undeclared `requests`.

### Performance

* `rolling`, `sma`, `ema`, `rsi`, `roc`, `macd` and `atr` are computed in numpy and are
  faster than their pandas equivalents, except `ema` on a short Series, where building
  the result Series takes about 17 µs: on `btc.csv` it takes 1.05x the time of pandas,
  and it is 3.3x faster at 1,000,000 rows. `sdev` still calls pandas. See the
  [benchmarks](docs/benchmarks.md).

### Packaging

* The package is published on PyPI as `ta-indicators` and imported as `ta_indicators`. Releases
  before 1.0.0 were published as `TAcharts` and imported as `TAcharts`, so imports need
  changing: `from TAcharts.indicators import sma` becomes
  `from ta_indicators.indicators import sma`.
* Relicensed under MIT. The repository held the GPLv3 text while the package metadata
  and PyPI declared MIT. The license is an SPDX expression, and the package metadata
  moved from `setup.py` to `pyproject.toml`, which requires setuptools 77 or later.
* The `ref` directory of third-party reference code is removed.
* The package is marked Production/Stable. The author is Carter Carlson, and the URL
  and README images point at `pegahcarter/ta-indicators`, the renamed repository.
* Dependency floors are set to versions with Python 3.9 wheels, and CI runs the tests on
  Python 3.9 to 3.15 and builds the package.
* Publishing a GitHub release uploads it to PyPI through trusted publishing.
