# fut_rsi2 v1: REJECTED

*Index futures RSI(2) reversion with the trend.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00022)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00022 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00284, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00284, 165238 values, 1444 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 1ef78a3e5c30cb8efbe283230dc757abc7cd54896a5a38170cab92af1ac46f63 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 137 | 54.7 | 0.4286 | -0.5969 | -0.0355 (0.054) | 0.869 | 13.24 | -0.249 | -0.339 | -1.0723 | 5.2 | 0.3114 |

Coverage: signals 2020-07-02 to exits 2025-10-03. Costs Rs 32687.0, net Rs -176188.0, round trips a year 25.7, turnover Rs 43784554.0 a year.

By year: 2020 14 trades 0.0234 R, 2021 29 trades 0.1197 R, 2022 26 trades -0.1638 R, 2023 24 trades -0.1527 R, 2024 23 trades 0.0647 R, 2025 21 trades -0.1061 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 114 trades 0.0032 R, below_200dma 23 trades -0.2275 R.
Sensitivity: costs doubled -0.0463 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
