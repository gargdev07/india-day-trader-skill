# vwap_reclaim v1: NOT_TESTABLE_INSUFFICIENT_DATA

*VWAP reclaim.* intraday strategy, intraday_5m timeframe. Universe: NSE EQ stocks (Nifty 50 / Next 50 lists).

| field | value |
| --- | --- |
| protocol status | RESEARCH (Phase 2: defined from the directive's cash strategy list; not yet tested) |
| data required | 5-minute OHLC, 5-minute volume |
| data source | none held: needs 5-minute NSE bars for 2020-07 to 2025-10 (docs/completion/INTRADAY_DATA_SOURCES.md) |
| dataset | - |
| decisive run | - (-), failed: - |
| validation | - (-), failed: - |
| latest revision validation | - (-) |
| baseline run (reported below) | -, -, engine - |
| holdout | sealed: not run (the protocol opens it only after a validation PASS, from a committed tree) |
| look-ahead audit | CLEAN (E00101) |
| data quality | - |
| trades sha256 | - |
| protocol sha256 / code | - / - |

Not testable: needs 5-minute bars; the only free history (Yahoo, ~60 sessions) lies inside the holdout

## Limitations

* no 5-minute history for 2020-2025 (paid source needs approval)
* no news-aware run (no company news archive applies)
* holdout sealed
