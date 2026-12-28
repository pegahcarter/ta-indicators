# Contributing to TA-Indicators

Bug reports, fixes and new indicators are welcome. Open an
[issue](https://github.com/pegahcarter/ta-indicators/issues) first for anything larger than
a small fix, so the approach can be agreed before you write it. Contributions are
licensed under the project's [MIT license](LICENSE).

## Set up

TA-Indicators supports Python 3.9 and later.

```bash
git clone https://github.com/pegahcarter/ta-indicators.git
cd ta-indicators
pip install -r requirements.txt
```

This installs the package in editable mode with the test dependencies. Nothing else is
needed to run the tests: the sample data is read from the `ohlcv` folder. The package ships
a copy of `ohlcv/btc.csv` in `ta_indicators/data`, so change both together.

## Check your change

```bash
pytest
```

`pytest` runs the tests in `tests/` and the examples in the docstrings. To type-check:

```bash
pip install -e ".[typing]"
mypy
```

CI runs both on every pull request, and the tests on Python 3.9 to 3.15, so avoid syntax
and library calls newer than 3.9 and the dependency floors in `pyproject.toml`.

## Adding or changing an indicator

Indicators live in `ta_indicators/indicators`, one function per file, and are re-exported from
`ta_indicators/indicators/__init__.py` and `ta_indicators/__init__.py`. Follow what the existing ones do:

* **Return the kind of array you are given.** A `pd.Series` in gives a `pd.Series` on the
  same index, and an array in gives an array. Use `@series_in_series_out`, which
  passes `NaN` through unchanged. `@pd_series_to_np_array` reads it as 0 (see
  [docs/wrappers.md](docs/wrappers.md)). The test file `tests/test_return_types.py`
  checks this for every indicator, so add yours to its table.
* **Return `NaN` where there is no value yet**, such as before the first full window, so
  that a chart leaves a gap and an average skips it.
* **Annotate it** with the `Array` type variable from `ta_indicators/_typing.py`, and add a
  line for it to `tests/typing_usage.py`.
* **Document it** with a docstring that says what it computes, its arguments, what it
  returns, the values before the first full window, and what it raises. Include a short
  example with a small input and its output: pytest runs it.
* **Test it** against an independent calculation, such as a straightforward loop or the
  pandas equivalent, on the bundled data (the `btc` fixture in `tests/conftest.py`) and
  on edge cases: empty input, `n` larger than the data, and `NaN`. If TA-Lib has it, add it
  to `tests/data/make_talib.py` and `tests/test_talib.py` too.
* **List it** in the Methods section of the README, and add an entry to
  `CHANGELOG.md` under an `Unreleased` heading at the top (add the heading if there is none). Say so there if a change alters what
  existing code gets back.

If a change affects speed, rerun the benchmarks and update the tables in
[docs/benchmarks.md](docs/benchmarks.md) and the charts in `benchmarks/img`. Update the
Benchmarks summary in the README if it no longer holds:

```bash
python benchmarks/benchmark.py --charts benchmarks/img
python benchmarks/peers.py --repeat 3 --charts benchmarks/img  # needs TA-Lib, ta and pandas-ta-classic
```

Timings vary from run to run, so say which rows moved between runs, as that page does.

If a change affects a chart, or a chart example in the README, draw the images in `img`
again and look at them:

```bash
python img/render.py
```

## Commits and pull requests

* Open pull requests against `master`, from a branch of your own.
* Keep each commit to one change, and write the message as `type(scope): summary` in the
  [Conventional Commits](https://www.conventionalcommits.org/) style, for example
  `fix(rolling): keep the first full window` or `docs: add a changelog`. The types in use
  are `feat`, `fix`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `refactor` and
  `style`. Add a short body only when the reason is not clear from the diff.
* A bug found while doing something else belongs in its own issue and its own change.
* Update the docs, comments and README text that describe what you changed, so nothing
  is left saying the old thing. PyPI shows the README too, so its links and images need
  full URLs.

## Releasing

Releases are uploaded to PyPI as `ta-indicators` by `.github/workflows/publish.yml` through
[trusted publishing](https://docs.pypi.org/trusted-publishers/), so there is no API token.

1. Set `version` in `pyproject.toml` and rename `Unreleased` in `CHANGELOG.md` to that
   version. Merge both to `master` once CI passes.
2. Publish a GitHub release whose tag is `v` plus the version, for example `v1.0.0`, from
   `master`. The workflow fails if the tag and the version differ.
3. Approve the run if the `pypi` environment has required reviewers.

PyPI does not accept the same version twice, so a bad release needs a new version number.
