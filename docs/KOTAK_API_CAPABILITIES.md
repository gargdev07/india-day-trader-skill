# Kotak Neo Trade API: every capability, and what it does for INDIA QUANT

Researched 16 November 2026 from Kotak's official Python SDK, `kotakneoapi` 3.0.13
(github.com/Kotak-Neo/kotak-neo-python: `docs/functions/**` and the package source), and Kotak's bulletin
"Kotak Neo Trade APIs just got more powerful".

**Correction.** Our 14 November source audit (`docs/completion/INTRADAY_DATA_SOURCES.md`) said Kotak has no historical
candle endpoint. That was wrong: we read the retired v2 SDK and an old support page. The current SDK documents one.

Kotak's market-data endpoints need only the **access token** (the Neo app's Trade API token) in the `Authorization`
header. No TOTP or MPIN session is needed. The host is `https://mis.kotaksecurities.com`, or the `baseUrl` returned
after login.

| Capability | Endpoint | Session needed | Used by INDIA QUANT | What it gives us |
|---|---|---|---|---|
| **Historical candles** | `GET market-data/1.0/historical/details` (`neosymbol`, `interval`, `fromdate`, `todate`) | access token | **Yes, from today**: `broker/kotak/history.py` | 1, 3, 5, 10, 15, 30 or 60-minute, daily and weekly candles: `[time, o, h, l, c, volume, oi]` (oi not populated yet). Maximum span per request: 30 days (1–5 min), 60 (10–15 min), 90 (30–60 min), 180 (D, W). No overall look-back limit is documented; `history-probe` measures it. Not available for mcx_fo or nse_com. Known defect: 1-minute requests return nothing for weekend special sessions. **This is the 5-minute history the intraday backtests were missing.** |
| Option chain | `GET market-data/1.0/watchlist/option-chain` | access token | Not yet | Live chain per underlying and expiry: LTP, OHLC, volume, OI and its change; futures with `instrument_type=fut`. No Greeks or IV. NSE's end-of-day bhavcopy already gives the backtests the same chain at the close, so this matters only for a live intraday options book. |
| Expiries | `GET market-data/1.0/watchlist/expiries` | access token | Not yet | Listed expiry dates per underlying. Our calendar rules plus the bhavcopy already cover the backtests. |
| Quotes | `GET script-details/1.0/quotes/neosymbol/{symbols}/{type}` | access token | Not used | Snapshot quotes. The SFeed WebSocket we record from is better for continuous data. |
| Scrip master | `GET script-details/1.0/masterscrip/file-paths` | access token | **Yes**: `instruments.py` | Daily instrument files (token, symbol, lot, expiry, strike). |
| Search scrip | SDK `search_scrip()` over the scrip master | – | Not needed | – |
| Market feed (SFeed WebSocket) | `wss://…/apifeed` | trade session (TOTP + MPIN) | **Yes**: the live recorder | Live ticks and index values. The old HS feed was retired on 15 Sep 2026; we already use SFeed. |
| Order feed WebSocket | `wss://<baseUrl host>/realtime` | trade session | No | Order and position updates. Only needed for real orders, which stay locked. |
| Orders: place, modify, cancel, order book, history, trades | `quick/order/*`, `quick/user/*` | trade session, static IP | **Dry-run only** (`dryrun.py`) | Real-money trading stays locked. Bracket and cover orders were discontinued on 1 Apr 2026; validity is DAY or IOC only. |
| Positions, holdings | `quick/user/positions`, `portfolio/v1/holdings` | trade session | No | Account state. Only relevant with real money. |
| Limits | `quick/user/limits` | trade session | No | Funds available. Same. |
| Margin required | `quick/user/check-margin` | trade session | Not yet | Exact SPAN and exposure margin for an F&O order. It could replace our margin estimate in the F&O simulator, but it needs a full session and does not accept `cde_fo`. |

## How to use the historical candles

Fetching uses your access token only. You type it at a hidden prompt; it is never saved, logged or shown.

```
python -m india_quant.broker.kotak history-probe                       # how far back Kotak serves 5-minute bars
python -m india_quant.broker.kotak history --top 50 --years 2          # top 50 stocks by traded value + Nifty 50 / Nifty Bank
python -m india_quant.intraday research --source kotak --top 50        # all 7 intraday strategies on Kotak's bars
```

The store is `../market_history/kotak/<interval>/<SYMBOL>.parquet`, outside the repository and outside qdata. Every
request is logged in `requests.jsonl`, and a re-fetch replaces candles instead of duplicating them.

The research harness's rules are unchanged:
- decisions use completed candles only;
- entry is at the next bar's open plus slippage;
- a bar that touches both stop and target counts as the stop;
- NSE intraday costs are applied.

Any result is research evidence, not approval. Approval still goes through the frozen protocol (pre-registration, PBO,
the holdout).
