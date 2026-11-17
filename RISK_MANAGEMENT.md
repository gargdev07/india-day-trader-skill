# Risk management

The risk engine (`india_quant/risk/engine.py`, account rules in `config/risk/limits.json`) checks every paper order. It is
deterministic, rejects by default when an input is missing or stale, and **never blocks an order that only reduces a
position**.

## Two sleeves, one limits file

The account's sizing and portfolio limits live in ONE file, `config/limits/portfolio.json`. The daily engine, the paper
broker, the intraday runtime and the research portfolio simulator all read it through `india_quant.limits`; the other
config files may not repeat its keys (fix plan B2). The capital is split into two **sleeves** (the user's decisions of
18 Nov 2026). Each sleeve has its own share of the capital, and its limits are percentages of **its** capital:

| | trading sleeve (30 %) | portfolio sleeve (70 %) |
| --- | --- | --- |
| holds | stop-based trades: per-stock, intraday, futures, options | monthly cross-sectional portfolios |
| sizing | 0.5 % of the sleeve lost at the stop, capped by the position limit | equal weight: the position limit |
| per trade | stop required; risk ≤ 1 % | stop required (it measures risk); no risk cap |
| positions | 5, each ≤ 20 % | 10, each ≤ 10 % |
| exposure | gross ≤ 80 %; one strategy ≤ 40 % | gross ≤ 100 % |
| stop-based risk | open risk ≤ 3 %, one strategy ≤ 2 %, correlated group ≤ 2 % | none: its risk is the market's |
| sector | ≤ 30 % | ≤ 30 % |
| own drawdown | new entries pause at a 10 % fall | new entries pause at a 20 % fall (it does not sell) |

A strategy's sleeve follows its research kind: `cross_sectional` strategies are in the portfolio sleeve, everything else
(including any strategy that is not a research strategy) in the trading sleeve.

## Account-wide limits, above both sleeves

| area | limit |
| --- | --- |
| orders | largest order Rs 50,000; 10 % cash buffer on the whole account |
| losses | today ≤ 2 %, this week ≤ 4 % (new risk refused), 6 losses in a row trips the kill switch |
| drawdown | the kill switch at 17 % of capital: never before a sleeve's own pause (0.3 x 10 + 0.7 x 20) |
| strategy | must be PAPER_APPROVED or PAPER_ACTIVE; suspended after 4 losses in a row |
| data | quote ≤ 10 s old, feed silent ≤ 60 s, equity computable from fresh marks |
| liquidity | order ≤ 5 % of volume or displayed size (the research gate uses 1 % of the day's volume) |
| options | Black-76 delta and vega limits; no naked short options |

Every entry is sized by one rule, `india_quant.limits.position_size`, in its sleeve; the backtest uses the same rule
(`india_quant.research.portfolio`, the `live` profile). The kill switch and suspension were exercised in the bridge tests:
a zero-edge strategy tripped both, as designed.

Research-side protection against fooling ourselves is in `BACKTEST_VALIDATION.md`: the development gate refuses
look-ahead, survivorship gaps, costs that do not reconcile and unrealistic fills.
