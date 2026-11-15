# opt_breakout_long_weekly v1: REJECTED

*Short-dated long call or put on a channel breakout.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00063)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00063 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00297, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00297, 112747 values, 2892 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 9e0f8134cad5108909de9191d86923bc7a628e24f688bf76d3b944b8b70c2b72 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 263 | 32.3 | 0.9379 | -0.7259 | -0.1882 (0.0599) | 0.617 | 58.16 | -1.233 | -1.533 | -1.008 | 3.4 | 0.4048 |

Coverage: signals 2020-07-02 to exits 2025-10-27. Costs Rs 14784.0, net Rs -269729.0, round trips a year 49.3, turnover Rs 506738.0 a year.

By year: 2020 30 trades 0.239 R, 2021 53 trades -0.3017 R, 2022 54 trades -0.1619 R, 2023 54 trades -0.1476 R, 2024 46 trades -0.3857 R, 2025 26 trades -0.2389 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 222 trades -0.2072 R, below_200dma 41 trades -0.0851 R.
Sensitivity: costs doubled -0.2007 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
