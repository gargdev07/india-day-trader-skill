# Intraday strategies on Kotak's own 5-minute history (16 November 2026)

**Data.** Kotak Neo `market-data/1.0/historical/details`, 5-minute bars, 15 Nov 2024 to 13 Nov 2026:
- 50 stocks: the largest by traded value on 13 Nov 2026, after excluding ETFs;
- plus the Nifty 50 and Nifty Bank indices;
- 1.14 million candles, 491 sessions.

Fetched with `python -m india_quant.broker.kotak history --top 50 --years 2`.

**Data notes.**
- Since 3 Aug 2026 Kotak's bars end at 15:10, not 15:25. Every exit here happens at or before 15:10, so no result
  depends on the missing bars.
- PNB and POLICYBZR are missing some months, because the local internet dropped during the fetch. Fill them with
  `history --symbols PNB,POLICYBZR --years 2 --refetch`.

**Simulation** (`india_quant.intraday.research`, unchanged rules):
- Each strategy uses its own rule on completed candles only.
- Entry is at the next bar's open plus 3 bps slippage.
- A bar that touches both the stop and the target counts as the stop.
- Time exit at 15:10.
- NSE intraday charges are applied on both orders.
- Risk is Rs 1,000 per trade.

Full figures: `intraday_kotak_backtest_2026-11-16.json`.

| Strategy | Trades | Win rate | Avg gross R | Avg net R | Net R, 90 % range | Positive months |
|---|---|---|---|---|---|---|
| intraday_orb | 12,074 | 41 % | −0.017 | **−0.097** | −0.110 … −0.083 | 3 / 25 |
| intraday_orb_volume | 1,426 | 42 % | +0.004 | **−0.073** | −0.116 … −0.033 | 8 / 25 |
| intraday_vwap_reclaim | 7,340 | 40 % | −0.054 | **−0.160** | −0.184 … −0.134 | 3 / 25 |
| orb_15m | 11,998 | 38 % | −0.049 | **−0.179** | −0.196 … −0.161 | 2 / 25 |
| vwap_reclaim | 12,144 | 40 % | −0.044 | **−0.157** | −0.172 … −0.142 | 2 / 25 |
| intraday_mean_reversion | 4,128 | 46 % | −0.191 | **−0.517** | −0.543 … −0.491 | 1 / 25 |
| **gap_and_go** | 224 | 53 % | +0.183 | **+0.133** | +0.035 … +0.227 | 17 / 25 |

## What this shows

- **Six of the seven lose money, conclusively.** Each has thousands of trades, and the whole 90 % range is below zero.
  Most of them are near zero or negative even before costs. Costs then turn them clearly negative: the opening-range
  and VWAP strategies paid about Rs 8–9 lakh in charges on Rs 1,000-risk trades.
- **gap_and_go is the only positive result:**
  - +0.13R per trade after costs, positive in 17 of 25 months;
  - its 90 % range is above zero;
  - most exits are at the time limit (171 of 224); 36 hit the stop and 17 hit the 2R target.

## Why gap_and_go is NOT approved

- **Selection bias.** The 50 stocks were chosen by traded value on 13 Nov 2026, which is after the test period. Stocks
  that became heavily traded are often ones that ran up, and a long-only gap strategy benefits from that.
- **Not pre-registered.** This was its first test. The frozen protocol requires a pre-registered test on a universe
  fixed in advance, PBO over a parameter grid, and the untouched holdout.
- **Only 224 trades in 2 years.**

The next honest step is a pre-registered gap_and_go test:
- a universe fixed as of each test date (for example, the Nifty 100 as of each date);
- Kotak data back as far as `history-probe` shows it goes;
- then the protocol's gates.

Until that passes, gap_and_go keeps running only in the intraday shadow book.
