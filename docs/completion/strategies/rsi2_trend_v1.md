# rsi2_trend v1: REJECTED

*RSI(2) pullback in an uptrend.* per_stock strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | daily OHLC, Nifty 50 close |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00010 (FAIL), failed: profit factor (net) |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | E00319, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00319, 6160863 values, 85176 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean; 1 trades end with the data |
| trades sha256 | e960ffdfa50abee94f19871d0676903db9a32444130f6c1b97c742eed2d1115b |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7761 | 62.4 | 0.3103 | -0.4936 | 0.008 (0.0058) | 1.043 | 156.0 | 0.186 | 0.252 | -1.0847 | 5.1 | 0.8789 |

Coverage: signals 2020-07-17 to exits 2025-10-31. Costs Rs 339474.0, net Rs 66154.0, round trips a year 1454.4, turnover Rs 37339950.0 a year.

By year: 2020 690 trades 0.1237 R, 2021 2031 trades 0.0181 R, 2022 945 trades -0.0737 R, 2023 1412 trades 0.0437 R, 2024 1983 trades -0.023 R, 2025 700 trades -0.0094 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 7761 trades 0.008 R.
Sensitivity: costs doubled -0.038 R; without the 5 best symbols 0.0034 R; validation slippage -, walk-forward OOS -, parameter neighbours -, PBO -, bootstrap lower 5 % -.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 7761 | 0 | 62.4 | 0.008 | 1.043 | 156.0 | 0.186 | -1.0847 |
| B_material_news | 6448 | 2754 | 63.2 | 0.0143 | 1.079 | 113.21 | 0.343 | -1.0853 |
| C_earnings | 7729 | 67 | 62.4 | 0.0079 | 1.043 | 156.12 | 0.185 | -1.0849 |
| C_deals | 7091 | 1467 | 62.9 | 0.0129 | 1.071 | 126.25 | 0.311 | -1.0851 |
| C_legal_regulatory | 7281 | 1038 | 62.7 | 0.01 | 1.055 | 133.05 | 0.241 | -1.0835 |
| C_management | 6782 | 2045 | 63.0 | 0.0121 | 1.066 | 123.53 | 0.288 | -1.0866 |
| C_market_commentary | 5892 | 3950 | 63.6 | 0.0163 | 1.09 | 98.58 | 0.389 | -1.0859 |
| C_other | 6251 | 3232 | 63.4 | 0.0109 | 1.059 | 124.54 | 0.256 | -1.0872 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
