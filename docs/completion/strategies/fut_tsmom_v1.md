# fut_tsmom v1: REJECTED

*Index futures time-series momentum.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00023)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00023 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00285, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00285, 108695 values, 1284 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 8beba7aaf274c83a380b691f9bf10b973a0ac3b60ac406c7404f5f3be64be31f |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 126 | 32.5 | 0.8081 | -0.8925 | -0.3391 (0.0799) | 0.437 | 42.81 | -1.797 | -1.786 | -1.0822 | 22.0 | 0.8132 |

Coverage: signals 2020-08-03 to exits 2025-10-10. Costs Rs 41300.0, net Rs -1351382.0, round trips a year 23.6, turnover Rs 55223977.0 a year.

By year: 2020 8 trades -0.7802 R, 2021 25 trades 0.1311 R, 2022 25 trades -0.6381 R, 2023 23 trades -0.174 R, 2024 24 trades -0.3331 R, 2025 21 trades -0.5627 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 106 trades -0.2731 R, below_200dma 20 trades -0.689 R.
Sensitivity: costs doubled -0.3516 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
