# opt_straddle_low_iv v1: REJECTED

*Long straddle when implied is under realised volatility.* options strategy, daily timeframe. Universe: NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day.

| field | value |
| --- | --- |
| protocol status | REJECTED (development stage FAIL (E00029)) |
| data required | NSE F&O bhavcopy OPTIDX daily OHLC and contracts, NSE F&O bhavcopy FUTIDX daily OHLC |
| data source | NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "optidx_sha256": "31f5a2d2b29a4231a82f4c69004d48c488a599b551b65728cf64b9ad61845560", "redated_expiries": {"BANKNIFTY": 7, "NIFTY": 1}} |
| decisive run | E00029 (FAIL), failed: trades, average net R, profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00303, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00303, 36512 values, 566 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | 0bb889c85a945bd4f5b7853faff7c1a29b729dd1ec88493d2c1d335b0599772c |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 55 | 41.8 | 0.3083 | -0.3393 | -0.0685 (0.051) | 0.653 | 5.22 | -0.498 | -0.629 | -0.5937 | 18.1 | 0.3438 |

Coverage: signals 2020-10-01 to exits 2025-06-19. Costs Rs 7636.0, net Rs -153572.0, round trips a year 10.3, turnover Rs 516870.0 a year.

By year: 2020 4 trades 0.2147 R, 2021 9 trades -0.0322 R, 2022 16 trades -0.0879 R, 2023 6 trades 0.0204 R, 2024 14 trades -0.0745 R, 2025 6 trades -0.3351 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 45 trades -0.0778 R, below_200dma 10 trades -0.0266 R.
Sensitivity: costs doubled -0.0746 R; without the 5 best symbols None R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage
* no news-aware run (no company news archive applies)
* holdout sealed
