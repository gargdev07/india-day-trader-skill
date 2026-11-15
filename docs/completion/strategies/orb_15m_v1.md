# orb_15m v1: REJECTED

*Opening-range breakout, 15 minutes.* intraday strategy, intraday_5m timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | REJECTED (failed the go-live test (negative or unstable after costs); confirmed on NSE official data in Phase 1c) |
| data required | 5-minute OHLC |
| data source | none held: needs 5-minute NSE bars for 2020-07 to 2025-10 (docs/completion/INTRADAY_DATA_SOURCES.md) |
| dataset | - |
| decisive run | - (-), failed: - |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | -, -, engine - |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | CLEAN (E00091) |
| data quality | - |
| trades sha256 | - |
| protocol sha256 / code | - / - |

Not testable: same (already rejected in earlier phases)

## Limitations

* no 5-minute history for 2020-2025 (paid source needs approval)
* no news-aware run (no company news archive applies)
* holdout sealed
