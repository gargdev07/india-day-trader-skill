# sector_momentum v1: REJECTED

*Sector momentum, monthly.* cross_sectional strategy, daily timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00017)) |
| data required | daily OHLC, Nifty 50 close, industry labels |
| data source | NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe |
| dataset | {"bars_to": "2025-10-31", "cash_eq_adjusted_sha256": "9c8d92db415c36c67bdd0f8eb476fa4a0405ced4dbd51234337d8fea2b276d21", "cash_exit_series_sha256": "0391e392ef3aa34da802c780606d69ae83420ab3b0c0270d9fd3c1e4c949ff64", "force_end_symbols": 41, "fund_units_excluded": 578, "index": "NSEI_2015-01-01_2026-11-13.json", "industry": "ind_nifty500list_2026-11-16.csv", "sessions": 2423, "symbols": 575, "universe_exclusion_sha256": "1dd768ed1c4f83bf3bff5a77b278573dc6a5426ffb9bff4b6564452374dc964f", "universe_months": 118} |
| decisive run | E00016 (PASS), failed: - |
| validation | E00017 (FAIL), failed: bootstrap lower 5 %, PBO (CSCV), both universe halves, without the 5 best stocks |
| latest revision validation | E00322 (FAIL) |
| baseline run (reported below) | E00321, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00321, 2885941 values, 2960 engine trades); engine-prefix re-audit on current data: 0 violations in 2960 trades (research/batch3) |
| data quality | fill_audit clean; cost_reconciliation clean; survivorship_check clean |
| trades sha256 | 14ede26f663bf48ee20cf4c955556757c8c5a5e357cbfb7091bb6074d12d4456 |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 268 | 46.6 | 1.0511 | -0.7309 | 0.1002 (0.071) | 1.257 | 16.72 | 0.496 | 1.009 | -1.0651 | 24.9 | 0.8014 |

Coverage: signals 2020-08-03 to exits 2025-10-01. Costs Rs 8946.0, net Rs 25483.0, round trips a year 50.2, turnover Rs 823941.0 a year.

By year: 2020 21 trades 0.3962 R, 2021 65 trades 0.2769 R, 2022 39 trades 0.0935 R, 2023 57 trades 0.0682 R, 2024 64 trades -0.0525 R, 2025 22 trades -0.165 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 268 trades 0.1002 R.
Sensitivity: costs doubled 0.0648 R; without the 5 best symbols -0.009 R; validation slippage 0.0739, walk-forward OOS 0.1155, parameter neighbours 89 %, PBO 0.4048, bootstrap lower 5 % -0.0566.

## News-aware comparison (research/news_experiments.py)

| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_baseline | 268 | 0 | 46.6 | 0.1002 | 1.257 | 16.72 | 0.496 | -1.0666 |
| B_material_news | 255 | 2613 | 45.1 | 0.0293 | 1.072 | 24.35 | 0.154 | -1.0839 |
| C_earnings | 267 | 69 | 46.8 | 0.0843 | 1.217 | 16.72 | 0.445 | -1.0666 |
| C_deals | 260 | 1414 | 45.4 | -0.0081 | 0.98 | 20.18 | -0.047 | -1.0733 |
| C_legal_regulatory | 268 | 1044 | 47.4 | 0.0586 | 1.151 | 16.67 | 0.31 | -1.0639 |
| C_management | 260 | 2061 | 45.0 | 0.023 | 1.055 | 26.18 | 0.122 | -1.0818 |
| C_market_commentary | 238 | 3555 | 50.0 | 0.0972 | 1.256 | 22.9 | 0.463 | -1.0676 |
| C_other | 248 | 3059 | 46.4 | 0.0517 | 1.123 | 22.26 | 0.251 | -1.0748 |

## Limitations

* one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)
* holdout sealed
