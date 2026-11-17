# B2: one limits file, and what the user's choice does (18 Nov 2026)

## The decision

On 18 Nov 2026 the user chose **10 names × 10 %** for the account. It is now in `config/limits/portfolio.json`, the
only place these limits live:

| limit | before | now | source of the change |
|---|---|---|---|
| open positions | 5 | **10** | the user's choice |
| largest position | 20 % of capital | **10 %** | the user's choice (tighter) |
| gross exposure | 80 % (engine) / 100 % (broker) | **100 %** | the user's choice (10 × 10 %) |
| risk per trade (sizing) | 0.5 % | 0.5 % | unchanged |
| largest risk per trade | 1 % | 1 % | unchanged |
| total open risk | 3 % | 3 % | unchanged |
| one strategy's exposure | 40 % | 40 % | unchanged |
| one strategy's risk | 2 % | 2 % | unchanged |
| largest order | Rs 50,000 | Rs 50,000 | unchanged |
| cash buffer | 10 % | 10 % | unchanged |

The daily engine, the paper broker, the intraday runtime and the research portfolio simulator now read these numbers
from that one file (`india_quant.limits`). `engine.json` and `limits.json` may not repeat them: a copy is refused at load
time. Every entry is sized by one rule, `india_quant.limits.position_size`. A parity test shows the engine, the intraday
runtime and the backtest size 20 different signals identically.

## Only the choice was applied; no other gate was loosened

The candidate shown before the decision (`research/B2_LIMIT_CANDIDATES.txt`) also had no open-risk cap, no per-strategy
caps and a 2 % cash buffer. Those were not part of the stated choice, and loosening a risk gate needs its own explicit
decision, so they are unchanged. Their effect, replayed on the recorded development trades (2020-08 to 2025-10):

| strategy | limits | CAGR % | max DD % | Sharpe | taken | invested | what refuses trades |
|---|---|---|---|---|---|---|---|
| momentum_12_1@3 | 10 × 10 %, other gates as they are | 4.0 | 4.8 | 1.17 | 215 / 508 | 9 % | open-risk cap (275) |
| momentum_12_1@3 | 10 × 10 %, open-risk and strategy caps lifted | 11.8 | 13.5 | 1.14 | 508 / 508 | 32 % | none |
| high52_trend@2 | 10 × 10 %, other gates as they are | 4.3 | 6.4 | 1.07 | 276 / 2849 | 15 % | open-risk cap (2,417) |
| high52_trend@2 | 10 × 10 %, open-risk and strategy caps lifted | 12.7 | 18.7 | 1.26 | 660 / 2849 | 41 % | position count (2,045) |
| lowvol_momentum@1 | 10 × 10 %, other gates as they are | 1.7 | 5.5 | 0.50 | 222 / 503 | 14 % | open-risk cap (251) |
| lowvol_momentum@1 | 10 × 10 %, open-risk and strategy caps lifted | 8.3 | 15.3 | 0.84 | 500 / 503 | 46 % | none |

NIFTYBEES over the same period: about 18–19 % CAGR, 16 % max drawdown.

**What this shows.** With 0.5 % risk per trade, a 3 % open-risk cap allows about 6 stop-sized positions, and a 40 %
strategy cap allows 4 positions of 10 %. So the account still cannot hold a 10-name portfolio. Even with those caps
lifted, risk-based sizing (0.5 % at a 3×ATR stop) buys positions of only 3–5 % each, so the account is 30–45 % invested.

This is why fix plan B9 (momentum v2) is a portfolio without per-name stops, sized at the position cap: these replays still
use the recorded stop-based trades.

## Still the user's decision

Whether a monthly portfolio strategy should be exempt from the stop-based caps (open risk, strategy exposure and risk),
and under what other protection (for example the drawdown kill switch alone), is a separate decision. It is not taken
here.

All figures are replays of recorded development-period trades. They are not adjusted for the 265 trials so far
(`research/TRIALS.md`), and the holdout is not read.
