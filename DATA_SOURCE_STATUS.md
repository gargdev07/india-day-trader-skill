# Data source status

As of 2026-11-10. Nothing here is paid for. No paid source is used or planned without the owner's decision.

| need | source | grade | state |
| --- | --- | --- | --- |
| Cash EOD prices, all series | NSE CM bhavcopy (`india_quant.data`) | official | ingested 2019 to 2026-11-09; daily via `python -m india_quant.live daily` |
| Corporate actions | derived from bhavcopy price breaks + ISIN follow-ons | derived | 735 splits/bonuses confirmed; unconfirmed candidates flagged, never guessed |
| Instrument master | NSE bhavcopies (`instruments_cash.parquet`) | official | used by the survivorship check; built from the same files as the prices |
| Index futures and options EOD | NSE F&O bhavcopy | official | ingested to 2026-11-09 |
| Nifty 50 / Bank Nifty history | Yahoo Finance (`^NSEI`, `^NSEBANK`) | unofficial | **the research calendar and the market filter come from it**; refreshed by the daily run |
| Industry labels | NSE Nifty 500 list | official, current only | not point in time |
| Intraday bars | Yahoo 5-minute, about 60 sessions | unofficial | intraday strategies are NOT TESTABLE in development |
| Bid/ask history | none free | - | spreads are modelled, never assumed zero |
| Live quotes | none connected | - | the paper broker replays EOD bars; live quotes need Kite Connect (paid) or a vendor |

**Open items**
- Research prices hold the EQ series only. 82 trades of about 62,000 are held through gaps when a stock leaves EQ, adding +92.6 R
  (`research/tester_validation/eq_gap_results.json`). The fix needs every series in the processed data.
- The Yahoo index lags NSE by a day at times (11-09 missing on 11-10). An official index source (NSE index bhavcopy) would remove the dependency.
- Automated downloads from NSE archives are rate-limited (0.6 s between requests). NSE's terms on automated access were not reviewed by a lawyer.
