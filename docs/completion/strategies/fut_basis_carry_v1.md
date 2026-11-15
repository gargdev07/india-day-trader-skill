# fut_basis_carry v1: REJECTED

*Index futures carry against its own norm.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00057)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC, Yahoo ^NSEI and ^NSEBANK daily closes (the cash index), checked against NSE's underlying column |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00057 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00280, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00280, 109448 values, 1314 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 666fee213424264fdc2bf1a6e9c23b5de264fcd99881f41d9c7378c71f4293cc |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 40.6 | 0.8198 | -0.861 | -0.1782 (0.0836) | 0.651 | 23.21 | -0.859 | -1.057 | -1.0705 | 23.0 | 0.8486 |

Coverage: signals 2020-07-01 to exits 2025-10-10. Costs Rs 42462.0, net Rs -964819.0, round trips a year 24.0, turnover Rs 56646947.0 a year.

By year: 2020 11 trades -0.524 R, 2021 24 trades 0.0267 R, 2022 23 trades -0.4659 R, 2023 26 trades 0.1494 R, 2024 22 trades -0.1777 R, 2025 22 trades -0.3155 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 106 trades -0.1469 R, below_200dma 22 trades -0.3289 R.
Sensitivity: costs doubled -0.1908 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
