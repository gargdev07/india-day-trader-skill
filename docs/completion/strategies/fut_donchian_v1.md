# fut_donchian v1: REJECTED

*Index futures channel breakout.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00021)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00021 (FAIL), failed: trades, average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00283, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00283, 212393 values, 692 engine trades); engine-prefix re-audit on current data: 0 violations in 692 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | b6d3ff6f4af1224635d80ad298c63cd2435d7189f1555b5635f905c98e917fe1 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 67 | 29.8 | 1.4014 | -0.9182 | -0.2258 (0.1613) | 0.649 | 24.16 | -0.462 | -0.756 | -1.3953 | 32.1 | 0.704 |

Coverage: signals 2020-07-02 to exits 2025-10-07. Costs Rs 25199.0, net Rs -288349.0, round trips a year 12.6, turnover Rs 33816619.0 a year.

By year: 2020 5 trades -0.5201 R, 2021 12 trades 0.7849 R, 2022 13 trades -0.5222 R, 2023 10 trades -0.0911 R, 2024 18 trades -0.7241 R, 2025 9 trades -0.1347 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 52 trades -0.2263 R, below_200dma 15 trades -0.2242 R.
Sensitivity: costs doubled -0.2474 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
