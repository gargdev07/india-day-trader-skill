# 5-minute history for the intraday strategies

Strategies affected: **gap_and_go, intraday_mean_reversion, vwap_reclaim**, and orb_15m, which was already rejected in an earlier phase.

They need NSE cash-equity 5-minute OHLCV for the liquid universe over the development period, 2020-07-01 to 2025-10-31, and the holdout, 2025-11-01 to 2026-10-30.

## What was evaluated (16 Nov 2026)

| provider | history depth (minute bars, equity) | cost | needs | licence / use | covers 2020-07? |
| --- | --- | --- | --- | --- | --- |
| Yahoo Finance (current harness) | about 60 sessions | free | nothing | personal use | **no**. The ~60 sessions lie in the holdout or forward period. |
| **Zerodha Kite Connect** historical API | equity "5+ years" of minute candles (Zerodha staff on the Kite forum); 1, 3, 5, 10, 15, 30 and 60 minute intervals | **Rs 500 per app per month** on Zerodha's current charges page. Older posts quote Rs 2,000, so verify before paying. GST treatment unclear. | a Zerodha trading account and a Kite Connect app; a login on your own machine | personal use; redistribution not allowed | **yes**: the only low-cost option found that reaches back to 2020 |
| **Dhan** Data API | last 5 years of 1, 5, 15, 25 and 60 minute candles, so currently from about Nov 2021 | **Rs 499 + GST per month** | a Dhan account | personal use | no: starts about Nov 2021 |
| **Upstox** Historical Candle V3 | minute candles **from January 2022**; 1 month per request for 1 to 15 minute intervals | free API with any Upstox plan (an Upstox account; an access token is required on every request) | an Upstox account; a login on your own machine | personal use | no: starts Jan 2022 |
| Angel One SmartAPI | 5-minute history about 90 to 100 days per request; reported caps near 500 candles; reported rate-limit errors | free with an Angel account | an Angel account | personal use | unclear; not recommended for bulk history |
| Kotak Neo (your broker) | **Corrected 16 Nov 2026:** the current SDK (kotakneoapi 3.0.13) documents `GET market-data/1.0/historical/details`, with 1-minute to weekly candles, 30 days per 5-minute request, and only the access token needed. Implemented in `india_quant/broker/kotak/history.py`; see docs/KOTAK_API_CAPABILITIES.md. | free with the account | your access token (hidden prompt) | per Kotak's terms | measured by `history-probe` |
| NSE Data and Analytics (exchange tick and snapshot data) | full exchange history | exchange tariff, Rs lakhs per year | a data licence agreement | licensed | yes, but cost is out of proportion for three rejected-family strategies |

Sources:
* [Zerodha Kite API charges](https://support.zerodha.com/category/trading-and-markets/kite-api/articles/what-are-the-charges-for-kite-apis)
* [Kite forum: historical depth](https://kite.trade/forum/discussion/16124/historical-15-minute-ohlc-data-availability-pricing-and-api-limits-for-equity-stocks)
* [Dhan historical data docs](https://dhanhq.co/docs/v2/historical-data/)
* [Dhan Data API pricing post](https://madefortrade.in/t/enhanced-dhanhq-data-apis-with-more-data-and-higher-rate-limits/50328)
* [Upstox Historical Candle V3](https://upstox.com/developer/api-documentation/v3/get-historical-candle-data/)
* [Angel SmartAPI forum: max days](https://smartapi.angelone.in/smartapi/forum/post/17309)
* [Kotak Neo API issue #70](https://github.com/Kotak-Neo/Kotak-neo-api-v2/issues/70)
* [NSE data products](https://www.nseindia.com/static/nse-data-and-analytics)

## Recommendation (needs your approval: it costs money)

**One month of Zerodha Kite Connect (about Rs 500).** Download 5-minute bars for 2020-06 to 2026-10, for the point-in-time liquid universe (about 250 names over time), then cancel.

* At 3 requests a second and 200 days per request, the download is a few hours.
* The bars go into a new store outside `qdata`, with per-file sha256 and provenance. `qdata` is not modified.

The free alternative is Upstox (no subscription, but an account). It covers only 2022-01 to 2025-10 of the development period, about 3.8 of the 5.3 years. Under the frozen protocol, a strategy tested on a shorter development window needs a protocol amendment, recorded before any run (a new protocol version). That is allowed, but it is a change you should decide on.

Either way, the login happens in your terminal (hidden prompts), never in this chat. Nothing is purchased or opened without your yes.

## What happens once data exists

1. **Build the store.** A new loader in the same shape as the intraday harness (`india_quant/intraday/research.py`) and `research.synthetic.intraday_sessions`. Each session is checked for completeness: 75 five-minute bars, flagged on gaps.
2. **Test.** The protocol's development stage for each of the four strategies, then validation on a PASS. The holdout is opened only after a validation PASS, and needs a committed tree.
3. **Audit.** The intraday causality audit (`causality.audit_intraday`), which already passes on synthetic sessions for all four rules.

Until then the three strategies stay **NOT_TESTABLE_INSUFFICIENT_DATA**. No daily bars are used in their place, and no synthetic data is presented as a result.
