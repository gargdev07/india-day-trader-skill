# opt_monthly_condor v1: REJECTED

*Monthly iron condor.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00028)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00028 (FAIL), failed: average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00302, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00302, 40 values, 1310 engine trades); engine-prefix re-audit on current data: 0 violations in 1310 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | c88bfb16565a00bbe61a3d3dee5136cda6af00341e9b037c38bc93a218dd7666 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 128 | 71.9 | 0.2024 | -0.7052 | -0.0529 (0.0391) | 0.733 | 9.65 | -0.493 | -0.547 | -1.0792 | 19.1 | 0.7501 |

Coverage: signals 2020-07-02 to exits 2025-10-24. Costs Rs 26799.0, net Rs -49288.0, round trips a year 24.0, turnover Rs 557107.0 a year.

By year: 2020 12 trades -0.1441 R, 2021 24 trades 0.0359 R, 2022 24 trades -0.216 R, 2023 24 trades -0.0839 R, 2024 24 trades 0.1175 R, 2025 20 trades -0.076 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 107 trades -0.0151 R, below_200dma 21 trades -0.2452 R.
Sensitivity: costs doubled -0.0793 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
