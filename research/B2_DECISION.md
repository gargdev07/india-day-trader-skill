# B2: one limits file, and two sleeves (18 Nov 2026)

## The decisions

On 18 Nov 2026 the user chose:
1. **10 names × 10 %** for portfolio strategies;
2. **separate sleeves** (option 3 of the four discussed): portfolio strategies and stop-based trades each get their own
   share of the capital and their own limits.

Both are in `config/limits/portfolio.json`, the only place these limits live. The daily engine, the paper broker, the
intraday runtime and the research portfolio simulator read it through `india_quant.limits`. `engine.json` and
`limits.json` may not repeat its keys: a copy is refused at load time.

| | trading sleeve | portfolio sleeve |
|---|---|---|
| share of capital (when a book runs both) | 30 % | 70 % |
| holds | per-stock, intraday, futures, options (stop-based) | cross-sectional monthly portfolios |
| sizing | 0.5 % of the sleeve at the stop, capped by the position limit | equal weight: 10 % of the sleeve |
| positions | 5, each ≤ 20 % | 10, each ≤ 10 % |
| stop-based caps | 1 % a trade, 3 % open, 2 % a strategy, 40 % a strategy's exposure | none |
| own drawdown | pause new entries at 10 % | pause new entries at 20 % (no forced selling) |

Account-wide, above both: largest order Rs 50,000; 10 % cash buffer; daily loss 2 % and weekly 4 % (no new risk);
6 losses in a row and the **account drawdown kill switch at 17 %**.

## Three things the decision implied, made explicit

1. **The account kill switch moves from 10 % to 17 %.** With one pool it was 10 %. A whole-account kill at 10 % would fire
   when the portfolio sleeve is down about 14 %, before its own 20 % pause, so the sleeve limit would mean nothing. The
   loader refuses any kill level below the capital-weighted sum of the sleeve pauses (0.3 × 10 + 0.7 × 20 = 17). This is
   a loosening at the account level that follows from the sleeve choice; lower the portfolio pause to lower it.
2. **A book splits its capital only across the sleeves it uses.** The engine sets them from the strategies it loads:
   - the intraday books and today's daily engine run trading strategies only, so they keep the whole capital in the
     trading sleeve, with exactly the limits they had before B2;
   - a book that also runs a portfolio strategy splits 30 / 70.
   - A broker or engine used on its own (tests) is one pool, as before.
3. **The 20 % pause is measured from the sleeve's realized peak, as % of its starting capital**, the way the account kill
   is measured. After large realized gains it pauses earlier than a 20 % fall from the equity peak would.

## What it does, on the recorded development trades (2020-08 to 2025-10)

These replays still use the recorded **stop-based** trades (3 × ATR stops), so they understate a true portfolio (fix plan
B9 tests one). On the sleeve's own capital:

| strategy | sleeve | CAGR % | max DD % | Sharpe | invested | refused |
|---|---|---|---|---|---|---|
| momentum_12_1@3 | portfolio (Rs 70,000) | 13.3 | 14.2 | 1.12 | 32 % | 129 while paused at the drawdown limit |
| lowvol_momentum@1 | portfolio | 7.3 | 16.2 | 0.71 | 48 % | 13 (no whole share) |
| residual_momentum@1 | portfolio | 7.2 | 14.8 | 0.71 | 41 % | 56 while paused |
| high52_trend@2 | trading (Rs 30,000) | 2.6 | 10.1 | 0.68 | 13 % | position count, open risk, pause |

NIFTYBEES over the same period: about 18–19 % CAGR, 16 % max drawdown.

Before the sleeves, under the old one-pool live limits, momentum_12_1 made 6.0 % CAGR at 13 % invested; under one pool
with 10 × 10 % but the stop-based caps unchanged, 4.0 % at 9 % invested.

All figures are replays of recorded development-period trades. They are not adjusted for the 265 trials so far
(`research/TRIALS.md`), and the holdout is not read. No status moves on them.
