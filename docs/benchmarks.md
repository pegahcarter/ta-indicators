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
| sma | 39.7 µs | 77.6 µs | 0.51x |
| rolling sum | 36.5 µs | 77.3 µs | 0.47x |
| rolling mean | 39.2 µs | 78.1 µs | 0.50x |
| rolling max | 57.2 µs | 113 µs | 0.51x |
| rolling min | 57.1 µs | 111 µs | 0.51x |
| ema | 66.4 µs | 63.2 µs | 1.05x |
| sdev | 124 µs | 122 µs | 1.01x |
| atr | 85.4 µs | 286 µs | 0.30x |
| roc | 15 µs | 66.9 µs | 0.22x |
| rsi | 148 µs | 226 µs | 0.65x |
| macd | 119 µs | 160 µs | 0.74x |

1,000,000 rows, median time per call:

| function | ta_indicators | pandas | ta_indicators / pandas |
|---|---:|---:|---:|
| sma | 7.31 ms | 9.65 ms | 0.76x |
| rolling sum | 6.78 ms | 9.54 ms | 0.71x |
| rolling mean | 7.45 ms | 9.66 ms | 0.77x |
| rolling max | 8.9 ms | 21.4 ms | 0.42x |
| rolling min | 8.11 ms | 21 ms | 0.39x |
| ema | 2.91 ms | 9.58 ms | 0.30x |
| sdev | 16.8 ms | 16.9 ms | 1.00x |
| atr | 21.4 ms | 23.1 ms | 0.92x |
| roc | 1.45 ms | 1.75 ms | 0.83x |
| rsi | 10.8 ms | 28.5 ms | 0.38x |
| macd | 6.96 ms | 12.6 ms | 0.55x |

</details>

## Wrapper overhead

Wrapper overhead on `close` as a pd.Series, median time per call:

| call | btc.csv (7,940 rows) | 1,000,000 rows |
|---|---:|---:|
| `@pd_series_to_np_array` (identity function) | 9.57 µs | 267 µs |
| `@args_to_dtype(np.array)` (identity function) | 4.11 µs | 271 µs |
| `sma(series)` | 39.7 µs | 4.34 ms |
| `sma.__wrapped__(ndarray)` (no conversion) | 29.9 µs | 4.03 ms |

## What the numbers show

* `rolling(fn="sum")` and `rolling(fn="mean")`, and `sma` built on them, use a numpy
  cumulative sum and are about 2x faster than pandas on `btc.csv` and 1.3x to 1.4x
  faster at 1,000,000 rows.  `atr`, which also uses it, is 3.3x and 1.1x faster.
* `rolling` max and min take each window's extreme from one prefix and one suffix scan
  over blocks of `n` (van Herk/Gil-Werman), which is O(n) whatever the window.  They are
  about 2x faster on `btc.csv` and 2.4x to 2.6x faster at 1,000,000 rows.
* `ema`, `rsi` and `macd` solve the smoothing recurrence in blocks of numpy operations.
  `ema` is 1.05x slower than pandas on `btc.csv` and 3.3x faster at 1,000,000 rows,
  `rsi` is 1.5x and 2.6x faster, and `macd` 1.35x and 1.8x.  `ema` returns a
  `pd.Series` on the input's index, as pandas' `ewm(...).mean()` does.  Building that
  Series added about 17 µs to a call that took 50 µs when it returned an array, which
  is the difference from pandas on `btc.csv`.  `ema` still passes input that holds `NaN`
  or `inf` to pandas, because pandas skips `NaN` when it weights the average.
* `roc` is 4.5x faster on `btc.csv` and 1.2x faster at 1,000,000 rows.
* `sdev` still calls pandas and runs at its speed.  A numpy version built from
  cumulative sums was no faster at 1,000,000 rows, so it was not kept.
* `@pd_series_to_np_array` passes a Series without `NaN` to the function without
  copying it.  The identity function returns its input, so the wrapper copies the
  result before wrapping it, and at 1,000,000 rows that copy is most of the 267 µs.
  For `sma`, the conversion and re-wrapping take about a quarter of the call on
  `btc.csv` and about 7% at 1,000,000 rows.

## Variation between runs

A second run matched these within 15% on every row except the ones below.  At
1,000,000 rows a call's time also depends on what ran before it in the same process:
`sma(series)` measures 4.3 ms in the wrapper table but 7.3 ms as the first row of the
1,000,000-row times.

| row | above | second run |
|---|---:|---:|
| rolling max and min, `btc.csv` | 57 µs | 93 µs |
| rolling max, 1,000,000 rows | 8.9 ms | 13.4 ms |
| rolling min, 1,000,000 rows | 8.11 ms | 13.5 ms |
| `sma`, 1,000,000 rows | 7.31 ms | 5.77 ms |
| rolling sum, 1,000,000 rows | 6.78 ms | 5.23 ms |
| rolling mean, 1,000,000 rows | 7.45 ms | 5.64 ms |
| `roc`, 1,000,000 rows | 1.45 ms | 1.08 ms |
