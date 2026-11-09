# Risk management

The risk engine (`india_quant/risk/engine.py`, limits in `config/risk/limits.json`) checks every paper order. It is
deterministic, rejects by default when an input is missing or stale, and **never blocks an order that only reduces a position**.

| area | limit |
| --- | --- |
| per trade | stop required; risk ≤ 1 % of capital |
| portfolio | open risk ≤ 3 %, correlated group ≤ 2 %, one sector ≤ 30 %, gross exposure ≤ 100 %, 5 open positions, 10 % cash buffer |
| losses | today ≤ 2 %, this week ≤ 4 %, drawdown ≤ 10 %, 6 losses in a row trips the kill switch |
| strategy | must be PAPER_APPROVED or PAPER_ACTIVE; suspended after 4 losses in a row |
| data | quote ≤ 10 s old, feed silent ≤ 60 s, equity computable from fresh marks |
| liquidity | order ≤ 5 % of volume or displayed size (the research gate uses 1 % of the day's volume) |
| options | Black-76 delta and vega limits; no naked short options |

The bridge sizes each entry at 0.5 % of equity at risk, capped at 20 % of equity per position. The kill switch and suspension were
exercised in the bridge tests: a zero-edge strategy tripped both, as designed.

Research-side protection against fooling ourselves is in `BACKTEST_VALIDATION.md`: the development gate refuses look-ahead,
survivorship gaps, costs that do not reconcile and unrealistic fills.
