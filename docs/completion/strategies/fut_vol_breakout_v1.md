# fut_vol_breakout v1: REJECTED

*Index futures volatility breakout (daily proxy).* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00061)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00060 (PASS), failed: - |
| validation | E00061 (FAIL), failed: bootstrap lower 5 %, parameter neighbours positive |
| latest revision validation | E00289 (FAIL) |
| baseline run (reported below) | E00288, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00288, 76558 values, 2592 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | cc2f3bfea278f7ef5abfcfbfb628a542084c71099ffe14bcef7c99c86c64f992 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 259 | 50.6 | 0.9417 | -0.7987 | 0.0815 (0.0656) | 1.207 | 19.32 | 0.479 | 0.815 | -1.3043 | 4.9 | 0.5295 |

Coverage: signals 2020-07-14 to exits 2025-10-24. Costs Rs 61189.0, net Rs 409102.0, round trips a year 48.5, turnover Rs 81263955.0 a year.

By year: 2020 24 trades 0.1059 R, 2021 41 trades -0.0957 R, 2022 53 trades 0.1959 R, 2023 46 trades 0.207 R, 2024 52 trades -0.1719 R, 2025 43 trades 0.2683 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 218 trades 0.0109 R, below_200dma 41 trades 0.457 R.
Sensitivity: costs doubled 0.0638 R; without the 5 best symbols None R; validation slippage 0.0367, walk-forward OOS 0.0118, parameter neighbours 44 %, PBO 0.2976, bootstrap lower 5 % -0.0373.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
