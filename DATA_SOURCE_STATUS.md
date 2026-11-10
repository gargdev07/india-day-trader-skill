# Data source status

As of 2026-11-10. Nothing here is paid for. No paid source is used or planned without the owner's decision.

| need | source | grade | state |
| --- | --- | --- | --- |
| Cash EOD prices, all series | NSE CM bhavcopy (`india_quant.data`) | official | ingested 2019 to 2026-11-09; EQ for entries, BE / BZ as exit-only days; daily via `python -m india_quant.live daily` |
| Corporate actions | derived from bhavcopy price breaks + ISIN follow-ons | derived | 735 splits/bonuses confirmed; unconfirmed candidates flagged, never guessed |
| Instrument master | NSE bhavcopies (`instruments_cash.parquet`) | official | used by the survivorship check; built from the same files as the prices |
| Index futures and options EOD | NSE F&O bhavcopy | official | ingested to 2026-11-09 |
| Nifty 50 / Bank Nifty history | Yahoo Finance (`^NSEI`, `^NSEBANK`) | unofficial | **the research calendar and the market filter come from it**; refreshed by the daily run |
| Industry labels | NSE Nifty 500 list | official, current only | not point in time |
| Intraday bars | Yahoo 5-minute, about 60 sessions | unofficial | intraday strategies are NOT TESTABLE in development |
| Bid/ask history | none free | - | spreads are modelled, never assumed zero |
| Live quotes | none connected | - | the paper broker replays EOD bars; live quotes need Kite Connect (paid) or a vendor |

**Execution-cost evidence.** No historical bid/ask, depth or order-level data is held, so every slippage figure is an
**estimate** (`config/execution/liquidity.json` scenarios). Empirical calibration would need licensed data. NSE licenses tick-by-tick
and order-book feeds through NSE Data & Analytics and authorised vendors (for example TrueData and Global Datafeeds, both real-time
vendors), and appears to offer a historical order-and-trade product. Whether any of them sells **historical** depth for NSE stocks and
options, and at what price, was not established: it needs a direct quote. Nothing was bought or downloaded.

**Open items**
- Fixed (protocol v15): BE / BZ days are in `processed/cash_exit_series_adjusted.parquet` and join each stock's bars as exit-only bars.
  The 82 gap trades' contribution fell from +92.6 R to +25.1 R (`BACKTEST_VALIDATION.md`).
- The Yahoo index lags NSE by a day at times (11-09 missing on 11-10). An official index source (NSE index bhavcopy) would remove the dependency.
- Automated downloads from NSE archives are rate-limited (0.6 s between requests). NSE's terms on automated access were not reviewed by a lawyer.
