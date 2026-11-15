# fut_basis_reversion v1: REJECTED

*Index futures basis reversion.* futures strategy, daily timeframe. Universe: NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY.

| field | value |
| --- | --- |
| protocol status | REJECTED (validation stage FAIL (E00059)) |
| data required | NSE F&O bhavcopy FUTIDX daily OHLC, Yahoo ^NSEI and ^NSEBANK daily closes (the cash index), checked against NSE's underlying column |
| data source | NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls |
| dataset | {"bars_to": "2025-10-31", "futidx_sha256": "0567be55e3a7a3f430ed8b28e7f159fc017a569d5a9f595af68eab226e542043", "instruments": {"BANKNIFTY": ["2019-07-01", "2025-10-31", 1573], "NIFTY": ["2019-07-01", "2025-10-31", 1573]}, "rolls": 152, "spot": {"BANKNIFTY": "NSEBANK_2015-01-01_2026-11-13.json", "NIFTY": "NSEI_2015-01-01_2026-11-13.json"}} |
| decisive run | E00058 (PASS), failed: - |
| validation | E00059 (FAIL), failed: bootstrap lower 5 %, PBO (CSCV) |
| latest revision validation | E00282 (FAIL) |
| baseline run (reported below) | E00281, revision_development, engine 5 |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | clean (E00281, 77628 values, 1834 engine trades) |
| data quality | fill_audit clean; cost_reconciliation clean |
| trades sha256 | c70411ff65ace31e69108b1a904ccdccbd2101ca2b1ad774a60638f1fd5f95ec |
| protocol sha256 / code | f851659b58a0f207798c5a06d973068df1484a00593b2ad0365e34a2b99d0a22 / 02ebc9f34129f3575fc83cc736cfdcbb65fb8585 |

## Baseline performance (development period, net of costs)

| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 177 | 57.6 | 0.5268 | -0.5257 | 0.0808 (0.048) | 1.363 | 6.57 | 0.63 | 1.055 | -1.0694 | 7.1 | 0.5038 |

Coverage: signals 2020-07-13 to exits 2025-10-28. Costs Rs 52712.0, net Rs 674484.0, round trips a year 33.2, turnover Rs 70062716.0 a year.

By year: 2020 16 trades -0.1333 R, 2021 37 trades 0.0979 R, 2022 28 trades 0.0389 R, 2023 35 trades -0.1085 R, 2024 35 trades 0.1764 R, 2025 26 trades 0.3597 R.
By regime (Nifty vs its 200-session average at the signal): above_200dma 156 trades 0.049 R, below_200dma 21 trades 0.317 R.
Sensitivity: costs doubled 0.067 R; without the 5 best symbols None R; validation slippage 0.0473, walk-forward OOS 0.0618, parameter neighbours 100 %, PBO 0.7262, bootstrap lower 5 % -0.0092.

## Limitations

* two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards
* no news-aware run (no company news archive applies)
* holdout sealed
