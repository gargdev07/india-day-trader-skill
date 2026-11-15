# fut_weekly_momentum v1: REJECTED

*Index futures one-month momentum, weekly.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00062)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00062 (FAIL), failed: profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00290, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00290, 116654 values, 5700 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | f8e59967da59b195c3dae0d374b23cf83ec008b91106c198fbca090ebd0cc1bf |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 554 | 48.9 | 0.4448 | -0.4122 | 0.007 (0.0234) | 1.033 | 19.49 | 0.107 | 0.172 | -1.0485 | 6.8 | 0.9826 |

Coverage: signals 2020-07-06 to exits 2025-10-28. Costs Rs 134878.0, net Rs -63887.0, round trips a year 103.8, turnover Rs 179993125.0 a year.

By year: 2020 50 trades 0.0505 R, 2021 104 trades 0.0979 R, 2022 104 trades -0.0186 R, 2023 104 trades 0.0151 R, 2024 106 trades -0.0829 R, 2025 86 trades 0.0038 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 470 trades 0.021 R, below_200dma 84 trades -0.0713 R.
Sensitivity: costs doubled -0.0022 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
