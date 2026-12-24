# Wrappers

`ta_indicators.wrappers` holds the decorators that convert what an indicator is given and
what it returns. Use them when you write your own indicator.

* `@args_to_dtype(dtype)`: Convert the first positional argument (the data) to a specific
  data type.  Later positional arguments, such as window lengths, are left as they are.

  ```python
  from ta_indicators.wrappers import args_to_dtype

  # Example: `src` is converted to a list
  @args_to_dtype(list)
  def indicator(src, n=2):
      pass
  ```

* `@pd_series_to_np_array`: Convert each `pd.Series` argument to an `np.array`, with `NaN` filled as `0`.  If the first argument is a `pd.Series` and the result has one value per row, the result is returned as a `pd.Series` on the same index.  A numeric Series without `NaN` is passed without a copy, so the function must not write into the array.  On an identity function, whose result the wrapper has to copy because it is the input, a call costs about 10 µs on a 7,940-row series, against 4 µs for `@args_to_dtype(np.array)` (see [Benchmarks](benchmarks.md)).

  ```python
  from ta_indicators.wrappers import pd_series_to_np_array

  # Example: `high`, `low`, and `close` are all converted into `np.array` data types
  @pd_series_to_np_array
  def atr(high, low, close, n=14):
      pass
  ```

* `@series_in_series_out`: Return the result as a `pd.Series` on the index of the first
  argument when that is a `pd.Series` or DataFrame and the result has one value per row,
  and as an `np.array` otherwise.  Arguments are passed through unchanged, so `NaN` is not
  filled as `@pd_series_to_np_array` does.  `ema`, `rsi`, `sdev`, `macd`, `macd_signal`,
  `macd_histogram`, `double_smooth`, `tsi` and `cmf` use it.

  ```python
  from ta_indicators.wrappers import series_in_series_out

  # Example: `ema(series)` is a `pd.Series` on the index of `series`
  @series_in_series_out
  def ema(src, n=2):
      pass
  ```
