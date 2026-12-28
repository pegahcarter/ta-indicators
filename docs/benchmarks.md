# Benchmarks

`benchmarks/benchmark.py` times each indicator against its pandas equivalent, on the
bundled `ohlcv/btc.csv` and on a 1,000,000-row synthetic random walk. Before timing a
pair it checks that both return the same values wherever both are defined. Each time
is the median of 7 `timeit` repeats. To rerun it:

```bash
pip install -r requirements.txt
python benchmarks/benchmark.py --charts benchmarks/img
```

`--rows` sets the size of the synthetic series, `--repeat` the number of repeats, and
`--charts` writes the charts below from the same run. The results are from an Intel Core
Ultra 7 355 on Linux 7.0 with Python 3.14.4, pandas 3.1.2, numpy 2.5.5 and matplotlib
3.11.2. In each row the longer bar is the slower call.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/btc-dark.svg">
  <img alt="ta_indicators vs pandas on btc.csv (7,940 rows), median time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/btc-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/synthetic-dark.svg">
  <img alt="ta_indicators vs pandas on a 1,000,000-row synthetic series, median time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/synthetic-light.svg">
</picture>

<details>
<summary>Exact times (a ratio below 1 means ta_indicators is faster)</summary>

btc.csv (7,940 rows), median time per call:

| function | ta_indicators | pandas | ta_indicators / pandas |
|---|---:|---:|---:|
| sma | 50.9 µs | 78.3 µs | 0.65x |
| rolling sum | 44.8 µs | 77.2 µs | 0.58x |
| rolling mean | 48.7 µs | 78.3 µs | 0.62x |
| rolling max | 66.4 µs | 116 µs | 0.57x |
| rolling min | 66.5 µs | 110 µs | 0.60x |
| ema | 72 µs | 64 µs | 1.13x |
| sdev | 131 µs | 124 µs | 1.06x |
| atr | 118 µs | 361 µs | 0.33x |
| roc | 23.7 µs | 66.5 µs | 0.36x |
| rsi | 169 µs | 226 µs | 0.75x |
| macd | 129 µs | 160 µs | 0.80x |

1,000,000 rows, median time per call:

| function | ta_indicators | pandas | ta_indicators / pandas |
|---|---:|---:|---:|
| sma | 6.54 ms | 10.4 ms | 0.63x |
| rolling sum | 7.61 ms | 10.6 ms | 0.72x |
| rolling mean | 11.2 ms | 10.6 ms | 1.06x |
| rolling max | 8.78 ms | 21.9 ms | 0.40x |
| rolling min | 8.79 ms | 21.8 ms | 0.40x |
| ema | 3.83 ms | 9.4 ms | 0.41x |
| sdev | 16.9 ms | 16.9 ms | 1.00x |
| atr | 15.8 ms | 23.6 ms | 0.67x |
| roc | 1.15 ms | 5.04 ms | 0.23x |
| rsi | 17.3 ms | 31.1 ms | 0.56x |
| macd | 11.5 ms | 16.4 ms | 0.70x |

</details>

## Wrapper overhead

Wrapper overhead on `close` as a pd.Series, median time per call:

| call | btc.csv (7,940 rows) | 1,000,000 rows |
|---|---:|---:|
| `@pd_series_to_np_array` (identity function) | 9.69 µs | 275 µs |
| `@args_to_dtype(np.array)` (identity function) | 4.04 µs | 264 µs |
| `sma(series)` | 48 µs | 6.1 ms |
| `sma.__wrapped__(ndarray)` (no conversion) | 31 µs | 7.62 ms |

## What the numbers show

* `rolling(fn="sum")` and `rolling(fn="mean")`, and `sma` built on them, use a numpy
  cumulative sum and are 1.5x to 1.7x faster than pandas on `btc.csv`.  At 1,000,000 rows
  their times vary too much between runs to say which is faster.
* `rolling` max and min take each window's extreme from one prefix and one suffix scan
  over blocks of `n` (van Herk/Gil-Werman), which is O(n) whatever the window.  They are
  about 1.7x faster on `btc.csv` and 2.5x faster at 1,000,000 rows.
* `ema`, `rsi`, `atr` and `macd` solve the smoothing recurrence in blocks of numpy
  operations.  `ema` is 1.13x slower than pandas on `btc.csv` and 2.5x faster at 1,000,000
  rows, `rsi` is 1.3x and 1.8x faster, `atr` 3.1x and 1.5x, and `macd` 1.2x and 1.4x.
  `ema` passes input that holds `NaN` or `inf` to pandas, because pandas skips `NaN` when
  it weights the average.
* The smoothing uses `einsum` for its dot products, which stays on one thread.  numpy's
  `dot` spreads them across threads, and `macd` on 1,000,000 rows then took from 14 to 59 ms
  in five separate processes, against 12 to 16 ms with `einsum`.
* `roc` is 2.8x faster on `btc.csv` and 4.4x faster at 1,000,000 rows.
* `sdev` still calls pandas and runs at about its speed.  A numpy version built from
  cumulative sums was no faster at 1,000,000 rows, so it was not kept.
* `@pd_series_to_np_array` passes a Series without `NaN` to the function without
  copying it.  The identity function returns its input, so the wrapper copies the
  result before wrapping it, and at 1,000,000 rows that copy is most of the 275 µs.
  For `sma`, the conversion and re-wrapping take about a third of the call on `btc.csv`
  and are lost in the variation at 1,000,000 rows.

## Other libraries

`benchmarks/peers.py` times six indicators against `ta` 0.11.0, `pandas-ta-classic` 0.9.0 and
TA-Lib 0.8.4 on the same machine. Every library gets the same Series and periods, and each
time is the best of 3 `timeit` repeats. `pandas-ta-classic` calls TA-Lib when that is
installed, so the script turns that off to time its own code. To rerun it:

```bash
pip install TA-Lib ta pandas-ta-classic
python benchmarks/peers.py --repeat 3 --charts benchmarks/img
```

The charts show the three Python packages, and the tables add TA-Lib. Each indicator has its
own scale, and the badge compares with the faster of the other two.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-btc-dark.svg">
  <img alt="Bar chart of ta-indicators, ta and pandas-ta-classic on btc.csv (7,940 rows), best time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-btc-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-synthetic-dark.svg">
  <img alt="Bar chart of ta-indicators, ta and pandas-ta-classic on 100,000 rows, best time per call" src="https://raw.githubusercontent.com/pegahcarter/ta-indicators/master/benchmarks/img/peers-synthetic-light.svg">
</picture>

btc.csv (7,940 rows), best time per call:

| function | ta-indicators | ta | pandas-ta-classic | TA-Lib |
|---|---:|---:|---:|---:|
| sma | 50.6 µs | 91.5 µs | 94.6 µs | 16.5 µs |
| ema | 85.7 µs | 75.2 µs | 252 µs | 16.5 µs |
| rsi | 196 µs | 551 µs | 1.04 ms | 29.1 µs |
| atr | 132 µs | 14.5 ms | 688 µs | 18 µs |
| roc | 21.1 µs | 123 µs | 120 µs | 15.5 µs |
| macd | 610 µs | 281 µs | 3.9 ms | 29.8 µs |

100,000 rows, best time per call:

| function | ta-indicators | ta | pandas-ta-classic | TA-Lib |
|---|---:|---:|---:|---:|
| sma | 408 µs | 672 µs | 677 µs | 137 µs |
| ema | 517 µs | 571 µs | 859 µs | 137 µs |
| rsi | 1.3 ms | 3.66 ms | 4.96 ms | 293 µs |
| atr | 804 µs | 183 ms | 1.9 ms | 146 µs |
| roc | 89.3 µs | 266 µs | 282 µs | 121 µs |
| macd | 4.29 ms | 1.89 ms | 58 ms | 246 µs |

* TA-Lib runs compiled C and is the fastest on every row but `roc` at 100,000 rows.
* `ta_indicators` is faster than `pandas-ta-classic` on every row, and faster than `ta` on
  every row but `macd` on both datasets and `ema` on `btc.csv`.
* `macd` is the line, the signal line and the histogram. `macd`, `macd_signal` and
  `macd_histogram` each compute the line again, and the other libraries compute it once.
  `ema(line, 9)` and `line - signal` give the other two lines without that.
* In a second run, `ema` took 71 µs on `btc.csv`, just ahead of `ta`. No other row changed
  order.

## Variation between runs

A second run of the pandas comparison matched the times above within 15% on every row except
these. Times at 1,000,000 rows also depend on what ran before in the same process.

| row | above | second run |
|---|---:|---:|
| `ema`, `btc.csv` | 72 µs | 87.1 µs |
| `macd`, `btc.csv` | 129 µs | 160 µs |
| pandas `atr`, `btc.csv` | 361 µs | 299 µs |
| `sma`, 1,000,000 rows | 6.54 ms | 21 ms |
| rolling sum, 1,000,000 rows | 7.61 ms | 12.6 ms |
| `ema`, 1,000,000 rows | 3.83 ms | 5.46 ms |
| `atr`, 1,000,000 rows | 15.8 ms | 13.3 ms |
| `rsi`, 1,000,000 rows | 17.3 ms | 20.9 ms |
| `macd`, 1,000,000 rows | 11.5 ms | 15.1 ms |
| `@pd_series_to_np_array`, 1,000,000 rows | 275 µs | 324 µs |
| `sma.__wrapped__`, 1,000,000 rows | 7.62 ms | 6.27 ms |
