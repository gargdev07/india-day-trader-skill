# Where every strategy runs (from 16 November 2026)

Every registered strategy version now runs forward on live or end-of-day NSE data, in a SIMULATED book of its own.
None is approved, so none trades in the main paper book. Approval still comes only from the research protocol's gates.

| Group | Versions | Where it runs | When it updates | How to see it |
|---|---|---|---|---|
| Daily stock strategies (per-stock and monthly cross-sectional) | 22 | Daily engine shadow book (`../paper_engine/shadow/shadow_ledger.sqlite`) | Each evening, after the 21:30 data run publishes the session | `python -m india_quant.engine shadow` |
| Futures (NIFTY / BANKNIFTY) | 8 | Forward tracker in the 21:30 daily run (`config/live/forward.json`) | Nightly | `../qdata/live/reports/latest.md` |
| Index options (NIFTY / BANKNIFTY chains) | 10 | Forward tracker in the 21:30 daily run; the option chain (`processed/optidx.parquet`) is now rebuilt nightly | Nightly | `../qdata/live/reports/latest.md` |
| Intraday runtime candidates (intraday_orb, intraday_orb_volume, intraday_vwap_reclaim) | 3 | Intraday shadow book (`../paper_intraday_shadow`) on the live Kotak feed | Live, 5-minute candles | `python -m india_quant.intraday telemetry --home ../paper_intraday_shadow` |
| Registered intraday strategies (orb_15m, vwap_reclaim, intraday_mean_reversion, gap_and_go) | 4 | The same intraday shadow book, through their own library rules (`RegistryIntraday`) | Live, 5-minute candles | The same |

The intraday strategies need the 09:15 candle. Start the day before 09:15:

    powershell -ExecutionPolicy Bypass -File scripts\start_trading_day.ps1

This starts the news service, the live feed (log in to Kotak in its window) and the intraday shadow book. It also
starts the daily engine if it is not running (for example after a Windows Update restart).

Forward results over a few sessions are not evidence of an edge. The research backtests are the evidence; the forward
record is what a future, pre-registered decision would rest on.
