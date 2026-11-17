# Risk management

The risk engine (`india_quant/risk/engine.py`, limits in `config/risk/limits.json`) checks every paper order. The account's
sizing and portfolio limits (positions, position size, gross exposure, open risk, risk per trade, cash buffer) live in ONE
file, `config/limits/portfolio.json`, read through `india_quant.limits` by the daily engine, the paper broker, the intraday
runtime and the research portfolio simulator; the other config files may not repeat them (fix plan B2, decided by the user
on 18 Nov 2026: 10 names x 10 %). It is
deterministic, rejects by default when an input is missing or stale, and **never blocks an order that only reduces a position**.

| area | limit |
| --- | --- |
| per trade | stop required; risk ≤ 1 % of capital |
| portfolio | open risk ≤ 3 %, correlated group ≤ 2 %, one sector ≤ 30 %, gross exposure ≤ 100 %, 10 open positions of at most 10 % each, 10 % cash buffer |
| losses | today ≤ 2 %, this week ≤ 4 %, drawdown ≤ 10 %, 6 losses in a row trips the kill switch |
| strategy | must be PAPER_APPROVED or PAPER_ACTIVE; suspended after 4 losses in a row |
| data | quote ≤ 10 s old, feed silent ≤ 60 s, equity computable from fresh marks |
| liquidity | order ≤ 5 % of volume or displayed size (the research gate uses 1 % of the day's volume) |
| options | Black-76 delta and vega limits; no naked short options |

Every entry is sized by one rule (`india_quant.limits.position_size`): 0.5 % of capital lost at the stop, capped at 10 % of
capital per position and the largest order; the backtest uses the same rule. The kill switch and suspension were
exercised in the bridge tests: a zero-edge strategy tripped both, as designed.

Research-side protection against fooling ourselves is in `BACKTEST_VALIDATION.md`: the development gate refuses look-ahead,
survivorship gaps, costs that do not reconcile and unrealistic fills.
