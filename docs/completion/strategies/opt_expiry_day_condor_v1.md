# opt_expiry_day_condor v1: REJECTED

*Expiry-day iron condor.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00064)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00064 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00300, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00300, 39 values, 5190 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | b7c53e250723280ab064ef53abf5644d1b516e0d1ef73b4eb418579f17452f95 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 476 | 66.8 | 0.2863 | -0.6861 | -0.0364 (0.0329) | 0.84 | 29.77 | -0.403 | -0.54 | -1.3599 | 0.0 | 0.1616 |

Coverage: signals 2020-07-01 to exits 2025-10-28. Costs Rs 91721.0, net Rs -46525.0, round trips a year 89.2, turnover Rs 379234.0 a year.

By year: 2020 52 trades -0.0801 R, 2021 93 trades 0.128 R, 2022 93 trades -0.0977 R, 2023 95 trades -0.107 R, 2024 93 trades -0.074 R, 2025 50 trades 0.0211 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 409 trades -0.0314 R, below_200dma 67 trades -0.0672 R.
Sensitivity: costs doubled -0.1569 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
