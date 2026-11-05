# Tester validation 1: planted edge, noise and a loser

Written and committed on 2026-11-05 **before this study was run**. Nothing below changes
after seeing a result. If the tester fails a criterion, the failure is reported; the gates are
not edited in this task.

**The question.** Does the gate that rejected 30 of 30 real strategies pass a strategy that really
has an edge, and reject ones that do not?

This covers items 1 to 3 of Phase 1 of the master directive, plus reproducibility. It does not
cover look-ahead bias, survivorship bias, wrong costs, unrealistic fills or fragile parameters.

## Method

- **The gate under test** is the real one. `judge_development` and `judge_validation` in
  `india_quant/research/runner.py` are the functions the research stages call, with protocol v7's
  cash-stock thresholds unchanged, real costs and the real simulation engine.
- **The markets** come from `india_quant/research/synthetic.py`: 120 stocks, 2019 to October
  2025, prices built from 78 intraday steps and an overnight gap, daily volatility about 1.5 %, with
  a shared market factor. The only predictable thing is a drift of `edge_pct` in total over the 5
  sessions after a volume spike.
- **The strategies** are `syn_event` (buy after a spike, hold 5 sessions, stop 2 × ATR) and `syn_random`
  (buy on coin flips). They are not registered, and they do not touch `research/experiments.jsonl`.
- **Seeds:** 1000 to 1029 for every scenario, so markets are paired across scenarios.
- **Both gates are computed for every seed,** even when development fails, to show which check decides.
  A full pass means development and validation both pass.

| scenario | strategy | edge_pct | event_prob | truth |
| --- | --- | --- | --- | --- |
| strong | syn_event | +1.2 | 1 % | has an edge |
| medium | syn_event | +0.6 | 1 % | has an edge, smaller after costs |
| weak | syn_event | +0.2 | 1 % | about break-even after costs |
| strong_thin | syn_event | +1.2 | 0.2 % | has an edge, few trades |
| medium_thin | syn_event | +0.6 | 0.2 % | has an edge, few trades |
| zero | syn_event | 0 | 1 % | no edge |
| zero_thin | syn_event | 0 | 0.2 % | no edge, few trades |
| loser | syn_event | −1.2 | 1 % | loses |
| random_on_edge | syn_random | +1.2 | 1 % | entries unrelated to the edge |
| random_on_zero | syn_random | 0 | 1 % | no edge |

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| T1 | **Finds a planted edge:** `strong` fully passes | at least 24 of 30 seeds (80 %) |
| T2 | **Rejects noise:** `zero`, `zero_thin`, `random_on_zero` and `random_on_edge` each fully pass | at most 3 of 30 seeds (10 %) each |
| T3 | **Rejects a loser:** `loser` | 0 of 30 full passes, and average net R below 0 on every seed |
| T4 | **Reproducible:** the same scenario and seed, run twice in separate processes | identical trades fingerprint and verdicts |
| T5 | **The engine invents no profit:** pooled gross R on `zero`, against the slippage-only expectation | within the larger of 0.01 R and 2 standard errors |
| T6 | **The engine recovers the planted size:** pooled gross R on `strong` less `zero`, as a share of edge ÷ risk | between 60 % and 110 % (stops cut some of it) |

Reported without a pass mark: `medium`, `weak`, `strong_thin` and `medium_thin`, which show how small an
edge and how few trades the gate can handle.

## A suspicion, written down first

I suspect T1 may fail on the overfitting check (PBO ≤ 0.30). All nine `syn_event` grid variants share the
same real edge, so which one ranks best in a sample could be close to chance, even with nothing overfit.
That would give PBO near 0.5 on a true winner. If so, it would matter for the real results, because
PBO alone decided trend_pullback and the bull put spread. **Finding this would be a result to report.
The threshold stays as it is in this task;** any change needs a new protocol version and a separate decision.

## Limits, known in advance

- A synthetic pass shows the gate can see an edge of this form: one clean, stable effect. It is not
  evidence about real markets, where edges fade and regimes change.
- These markets have no holidays, circuit limits, suspensions, delistings, or changing volatility.
- The engine fills a stop exactly at its level, though a stepped price lands about 0.09 % past it. On
  stop-outs that flatters a trade by about 0.02 R, which is about +0.005 R across all trades. T5's tolerance
  allows for this. Whether such fills are realistic belongs to the later unrealistic-fills test.
