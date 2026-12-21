# Data source status

Updated 2026-12-11. No paid source is used. The downloaded NSE history in
`../qdata` supports research and local instrument classification. Normal
paper sessions use Kotak's live feed for current quotes. See
`docs/DATA.md` for when each source is used.

| need | source | grade | state |
| --- | --- | --- | --- |
| Cash EOD prices, all series | NSE CM bhavcopy (`india_quant.data`) | official | ingested 2019 to 2026-11-09; EQ for entries, BE / BZ as exit-only days; daily via `python -m india_quant.live daily` |
| Corporate actions | derived from bhavcopy price breaks + ISIN follow-ons | derived | 735 splits/bonuses confirmed; unconfirmed candidates flagged, never guessed |
| Instrument master | NSE bhavcopies (`instruments_cash.parquet`) | official | used by the survivorship check; built from the same files as the prices |
| Index futures and options EOD | NSE F&O bhavcopy | official | ingested to 2026-11-09 |
| Nifty 50 / Bank Nifty closes, forward period | NSE F&O bhavcopy (UDiFF): the underlying price every NIFTY / BANKNIFTY contract reports (`processed/index_eod.parquet`, `india_quant.data.index_eod`) | official | protocol v19: market filter, relative strength and futures basis in forward runs; 2024-07-08 to 2026-11-12, no missing session; validated (contracts agree, plausible level and move, indices not swapped) and rebuilt by the daily run's required `index` step |
| Nifty 50 / Bank Nifty history, development and holdout | Yahoo Finance (`^NSEI`, `^NSEBANK`) | unofficial | the development and holdout calendar and market filter; kept as recorded (no NSE close exists before 2024-07-08); no longer downloaded by the daily run |
| Industry labels | NSE Nifty 500 list | official, current only | not point in time |
| Intraday bars | Yahoo 5-minute, about 60 sessions | unofficial | intraday strategies are NOT TESTABLE in development |
| Bid/ask history | none free | - | spreads are modelled, never assumed zero |
| Live quotes | Kotak Neo Trade API WebSocket | live broker feed | authenticated connection confirmed; order and position reports returned Kotak's documented No Data response in the tested session. `python -m india_quant.intraday live` records live quotes and simulates paper orders |

**Execution-cost evidence.** No historical bid/ask, depth or order-level data is held, so every slippage figure is an
**estimate** (`config/execution/liquidity.json` scenarios). Empirical calibration would need licensed data. NSE licenses tick-by-tick
and order-book feeds through NSE Data & Analytics and authorised vendors (for example TrueData and Global Datafeeds, both real-time
vendors), and appears to offer a historical order-and-trade product. Whether any of them sells **historical** depth for NSE stocks and
options, and at what price, was not established: it needs a direct quote. Nothing was bought or downloaded.

**Open items**
- Fixed (protocol v15): BE / BZ days are in `processed/cash_exit_series_adjusted.parquet` and join each stock's bars as exit-only bars.
  The 82 gap trades' contribution fell from +92.6 R to +25.1 R (`BACKTEST_VALIDATION.md`).
- Fixed for the forward period (protocol v19, 2026-11-13): the Yahoo index lagged NSE by a day or more and left out special sessions (2025-02-01, 2026-02-01, 2026-11-08). The forward index now comes from NSE's F&O bhavcopy; it equals Yahoo to the paisa on all 581 (Nifty 50) and 580 (Nifty Bank) shared sessions. The meaning of NSE's `UndrlygPric` field rests on that agreement and on every contract reporting one value a day; NSE's field specification was not fetched.
- Automated downloads from NSE archives are rate-limited (0.6 s between requests). NSE's terms on automated access were not reviewed by a lawyer.
