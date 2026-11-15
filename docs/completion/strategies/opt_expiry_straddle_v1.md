# opt_expiry_straddle v1: REJECTED

*Expiry-day long straddle.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00065)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00065 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00301, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00301, 40 values, 5400 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | ec0af624115c9497ffb780ebfbf9fd36ada38b24031513153d7fb19f1e9dfd2d |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 492 | 33.1 | 0.6541 | -0.5311 | -0.1384 (0.0312) | 0.61 | 70.4 | -1.513 | -1.591 | -0.9533 | 0.0 | 0.1632 |

Coverage: signals 2020-07-01 to exits 2025-10-28. Costs Rs 50590.0, net Rs -393175.0, round trips a year 92.2, turnover Rs 877934.0 a year.

By year: 2020 54 trades -0.0473 R, 2021 98 trades -0.1656 R, 2022 96 trades -0.1098 R, 2023 100 trades -0.1279 R, 2024 94 trades -0.1752 R, 2025 50 trades -0.1907 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 424 trades -0.1432 R, below_200dma 68 trades -0.1084 R.
Sensitivity: costs doubled -0.163 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
