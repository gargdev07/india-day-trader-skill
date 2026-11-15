# fut_turn_of_month v1: REJECTED

*Index futures turn of the month.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00025)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00024 (PASS), failed: - |
| validation | E00025 (FAIL), failed: bootstrap lower 5 %, PBO (CSCV) |
| latest revision validation | E00287 (FAIL) |
| baseline run (reported below) | E00286, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00286, 39236 values, 1156 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 6eb078ba1326ebc50d546d989557d061e268a2ce352903d431c8ddf8e33a1647 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 114 | 55.3 | 0.8086 | -0.6491 | 0.1565 (0.0827) | 1.539 | 8.46 | 0.648 | 1.089 | -1.0835 | 6.7 | 0.2335 |

Coverage: signals 2020-07-28 to exits 2025-09-29. Costs Rs 23629.0, net Rs 225752.0, round trips a year 21.4, turnover Rs 31388136.0 a year.

By year: 2020 10 trades 0.2801 R, 2021 22 trades 0.074 R, 2022 20 trades 0.5673 R, 2023 20 trades 0.3974 R, 2024 22 trades -0.1129 R, 2025 20 trades -0.1698 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 94 trades 0.1416 R, below_200dma 20 trades 0.2266 R.
Sensitivity: costs doubled 0.1449 R; without the 5 best symbols None R; validation slippage 0.1255, walk-forward OOS 0.0926, parameter neighbours 100 %, PBO 0.5794, bootstrap lower 5 % -0.0142.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
