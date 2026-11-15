# opt_bull_put_spread v2: RESEARCH_CANDIDATE

*Monthly bull put spread in an uptrend.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | VALIDATION (validation stage PASS (E00273)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00272 (PASS), failed: - |
| validation | E00273 (PASS), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00272, development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00272, 75921 values, 1088 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | c7a4602a1ef9622b4090824bd438d20655b1bec6895998b983601bac6e693bd8 |
| protocol sha256 / code | bb04dfb12d7ca45ea230c5bdcfea09fafee0d851b404d4d33007210617560f05 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 103 | 90.3 | 0.094 | -0.3551 | 0.0504 (0.0148) | 2.463 | 1.06 | 1.426 | 2.051 | -0.4576 | 10.6 | 0.4043 |

Coverage: signals 2020-07-30 to exits 2025-10-07. Costs Rs 10644.0, net Rs 63660.0, round trips a year 19.3, turnover Rs 189545.0 a year.

By year: 2020 7 trades 0.0958 R, 2021 24 trades 0.0659 R, 2022 16 trades 0.0239 R, 2023 21 trades 0.0792 R, 2024 24 trades -0.0046 R, 2025 11 trades 0.0916 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 101 trades 0.0499 R, below_200dma 2 trades 0.0793 R.
Sensitivity: costs doubled 0.0381 R; without the 5 best symbols None R; validation slippage 0.0414, walk-forward OOS 0.05, parameter neighbours 100 %, PBO 0.2381, bootstrap lower 5 % 0.0245.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* development period already seen by v1 and its revision: only the holdout is independent
* holdout not run: the protocol runs it only from a committed git tree, and commits were not authorised
* holdout sealed
