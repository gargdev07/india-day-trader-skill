# Backtest validation

Can the tester be trusted? This file records the evidence, test by test. Synthetic results here say
something about the test procedure and **nothing about any real market or strategy**.

| Phase 1 item | state |
| --- | --- |
| 1. Known profitable strategy | **Tested: passes** |
| 2. Random strategy, no edge | **Tested: rejected** |
| 3. Deliberately losing strategy | **Tested: rejected** |
| Reproducible results | **Tested: identical** |
| 4. Look-ahead bias | **Tested: all planted cheats caught.** It also found real defects, still open |
| 5. Survivorship bias | Not tested yet |
| 6. Incorrect transaction costs | Not tested yet |
| 7. Unrealistic fills | Not tested yet |
| 8. Performance that vanishes with small parameter changes | Not tested yet |

**Gate A (research engine trustworthy) is not passed.** Items 5 to 8 are untested, and the engine defects
found under item 4 are not repaired.

## Tester validation 1: planted edge, noise and a loser

- **Pre-registered:** `research/tester_validation/PREREGISTRATION.md`, committed in `a1e2ccd` before the run.
- **Run from:** clean commit `a1e2ccd`, on 2026-11-05: 10 scenarios × 30 seeds = 300 synthetic markets.
- **Re-run** from clean commit `84a4d6f`, because `syn_random` no longer seeds from a price and the gate gained the
  look-ahead audit. Every criterion passed again with the same values, and none of the 300 runs was flagged by the audit.
  The first run's records stay in git history at `43eaa70`.
- **Records:** `research/tester_validation/results.json`, `experiments.jsonl` (its own hash chain).
- **Re-run:** `python research/tester_validation/run_study.py`. Seeds are fixed.
- **Gate under test:** the real `judge_development` and `judge_validation`, protocol v7 cash-stock
  thresholds, real costs, real simulation engine.

### Pre-registered criteria: all six met

| id | criterion | required | result | |
| --- | --- | --- | --- | --- |
| T1 | Finds a planted edge (`strong`) | at least 24 of 30 | **26 of 30** | pass |
| T2 | Rejects noise (4 scenarios) | at most 3 of 30 each | **0, 0, 0, 0 of 30** | pass |
| T3 | Rejects a loser | 0 of 30, net R below 0 on every seed | **0 of 30**, highest −0.276 R | pass |
| T4 | Reproducible in new processes | identical | **10 of 10 pairs identical** | pass |
| T5 | Invents no profit | within 0.01 R or 2 SE of slippage-only | gross −0.0097 R vs −0.0139 R: **gap +0.0042 R** | pass |
| T6 | Recovers the planted size | 60 % to 110 % | **97 %** (+0.268 R of +0.276 R) | pass |

### All scenarios

Pass counts are out of 30 seeds. R is the amount risked; gross and net are before and after costs, and both
include slippage.

| scenario | trades | gross R | net R | passed development | **fully passed** | most common failures |
| --- | --- | --- | --- | --- | --- | --- |
| strong | 1,461 | +0.258 | +0.190 | 30 | **26** | PBO (4) |
| strong_thin | 322 | +0.231 | +0.163 | 30 | **21** | PBO (9) |
| medium | 1,462 | +0.123 | +0.055 | 24 | **9** | doubled costs (19), PBO (12), bootstrap (11) |
| medium_thin | 322 | +0.103 | +0.035 | 15 | **3** | bootstrap (25), doubled costs (23), PBO (22) |
| weak | 1,462 | +0.034 | −0.034 | 0 | **0** | all |
| zero | 1,463 | −0.010 | −0.077 | 0 | **0** | all |
| zero_thin | 322 | −0.021 | −0.089 | 0 | **0** | all |
| random_on_zero | 1,585 | −0.006 | −0.074 | 0 | **0** | all |
| random_on_edge | 1,585 | +0.007 | −0.061 | 0 | **0** | all |
| loser | 1,464 | −0.259 | −0.326 | 0 | **0** | all |

### What this shows

- **The gate can pass a real edge.** "It rejects everything" is no longer the explanation for 30 of 30 real
  rejections, at least for an edge of this form and size.
- **The engine is unbiased here.** With no edge it loses only its slippage and costs, and it recovers 97 % of a
  planted edge.
- **My written suspicion was wrong for a strong edge.** I expected PBO near 0.5 on a true winner. It averaged 0.15
  on `strong`. The variants did not tie as I assumed. A likely reason, not tested, is that some variants capture more of the edge than others, so the ranking holds between samples.
- **The gate needs a large edge.** This matters most for reading the real results:

| true net edge | with about 1,460 trades | with about 320 trades |
| --- | --- | --- |
| about +0.17 to +0.19 R | 26 of 30 pass | 21 of 30 pass |
| about +0.04 to +0.06 R | 9 of 30 pass | 3 of 30 pass |

  So **most of the time, a real edge of about +0.05 R would be rejected.** Real rejections at that size, such as the
  bull put spread (+0.051 R on 103 trades), do not show that no edge exists. They mean this gate could not
  confirm one. Real strategies in the +0.11 to +0.15 R range sit between these rows, and were never
  tested at that size here. This is what a false negative rate looks like, and the
  directive's "insufficient evidence" label (Phase 2) exists for such cases. No verdict is changed by this.

### Limits: what this does NOT show

- **Few seeds.** 26 of 30 has a 95 % range of about 69 % to 96 %, so the true rate could be under the 80 % mark. 0 of
  30 only bounds the false-positive rate at about 12 % per scenario, or about 3 % pooled over the 120 no-edge runs.
- **Costs did much of the rejecting.** No-edge strategies here lose about 0.07 R a trade to costs, so they fail
  easily. This study does not show how the statistical checks treat lucky noise with low costs, or the best of many
  tried variants. Real selection among many ideas is harder than a single test of one idea.
- **A clean, stable edge in a simple market.** There are no regimes, fading edges, crashes, holidays, circuit limits,
  suspensions, delistings or changing volatility. Real edges are messier and the real false-negative rate is likely worse.
- **Cash stocks only.** The futures and options gates and engines were not tested here.
- **Holdout not tested.** The one-time holdout stage was not part of this study.
- **Stop fills are generous.** Fills sit exactly at the stop while a stepped price lands about 0.09 % past it. That
  appears in T5's small positive gap (+0.0042 R), which is inside tolerance and not statistically different from
  zero. It belongs to item 7.

## Tester validation 2: look-ahead bias

- **Pre-registered:** `research/tester_validation/PREREGISTRATION_2_lookahead.md`, committed in `84a4d6f` before the run.
- **Audit code:** `india_quant/research/causality.py`, now part of the development gate (protocol v8).
- **Records:** `research/tester_validation/lookahead_results.json`, `lookahead_experiments.jsonl` (45 runs);
  the real audits are E00068 to E00101 in `research/experiments.jsonl`.
- **Re-run:** `python research/tester_validation/run_lookahead.py --study`, then `--real --root ../qdata`.

### Pre-registered criteria: all six met

| id | criterion | required | result | |
| --- | --- | --- | --- | --- |
| L1 | Every cheat flagged | 5 of 5, for each of 7 | **35 of 35** | pass |
| L2 | No false alarm on clean controls | 0 of 10 | **0 of 10** | pass |
| L3 | Cheats fail the development gate through this check | 35 of 35 | **35 of 35** | pass |
| L4 | Planted engine peek flagged, real engine not | yes | **21 differences vs 0**, over about 14,000 trades | pass |
| L5 | Repeats exactly in new processes | identical | **9 of 9 identical** | pass |
| L6 | All 34 real strategies audited and recorded | 34 of 34 | **34 of 34.** 20 clean, 14 flagged: see below | pass |

### The cheats fool the performance checks

All on markets with **no edge at all**, so any profit comes from the cheat.

| cheat | average net R | passed all performance checks | caught by the audit |
| --- | --- | --- | --- |
| Monthly rank on the next 21 sessions | +2.729 | 5 of 5 | 5 of 5 |
| Future return as a feature | +0.692 | 5 of 5 | 5 of 5 |
| Reads tomorrow's bar | +0.335 | 5 of 5 | 5 of 5 |
| Skips days before a fall | +0.193 | 5 of 5 | 5 of 5 |
| Exits before a fall | +0.109 | 5 of 5 | 5 of 5 |
| Reads tomorrow's index | +0.001 | 1 of 5 | 5 of 5 |
| Whole-series statistics | −0.066 | 0 of 5 | 5 of 5 |

**26 of 35 cheating runs passed every performance check.** Before this task the gate had no defence against them. Any
real strategy that peeked would have looked like a winner, though none reached a pass here. Earlier rejections
are not affected, since this check only adds a way to fail.

### What the audit found in the real code

The audit is on real data, development period only. It reports no P&L, and no rule, lock or status changed. Each flag was
investigated, and **none of those examined was a false alarm:** each comes from something real in the code.

| finding | strategies | cause | size | state |
| --- | --- | --- | --- | --- |
| **Rule reads an adjusted price level** | breakout_20d, bull_flag, reclaim_ma20, oversold, oversold_bounce | `min_price = 50` is checked on split-adjusted prices, which depend on later splits. Confirmed: with `min_price = 0` all five are clean | 59 to 90 flagged cuts each | Open; all five already rejected |
| **Monthly picks dropped on future information** | momentum_12_1, rs_momentum, sector_momentum | The engine drops a pick when its stock has no bar on the next rebalance date. A stock suspended next month disappears, which may hide real losses | 15 of 498, 19 of 490, 4 of 265 trades (3 %, 4 %, 2 %) | **Open: a real engine look-ahead** |
| **Kept because the data ends** | rs_momentum | The same pick is kept if the stock's data stops before the period's end, which is also known only later (RELINFRA) | 1 pick | Open |
| **Overlapping position at the data's end** | high52_trend, rvol_breakout, volatility_expansion, fut_donchian, opt_bull_put_spread, opt_monthly_condor, breakout_20d | A position the data cannot finish is forgotten, so a later signal opens a second one on the same instrument | 2 of 62,013 cash trades in the recorded runs; shows up mostly on cut data. Futures and options not counted | Open |
| **Last monthly rebalance is skipped** | The three monthly strategies | A pick needs a following rebalance date, so the last one in any dataset never trades | One month at the end of the period | Open |

**How far these causes are confirmed.** All 23 flagged trades stored for the cash strategies examined fit these causes, and
the `min_price` cause was confirmed by removing it. RELINFRA's cause comes from reading the code, and fits the one pick
counted. The records store only the first 20 flags per strategy. `breakout_20d`'s one engine flag and the futures and options
flags (`fut_donchian`, `opt_bull_put_spread`, `opt_monthly_condor`) read like the overlap case, but were not individually traced.

**What this means for results.**

- The three monthly strategies' results may be flattered, because stocks with a gap the next month were left out. Their direction
  is unknown until repaired. All three are already rejected, so **no verdict can move to a pass from this alone**, but
  momentum_12_1's +0.153 R, the highest of the reference results, should be treated with extra caution.
- **While these engine defects stand, the gate can fail a clean strategy**: any new monthly or long-holding strategy may be
  flagged because of the engine. That is the safe direction, but it blocks new research until repaired.

### Limits

- **It cannot see hindsight in the rules:** a parameter tuned on past results, or a strategy chosen because it worked. That is
  what pre-registration and the holdout are for.
- **It samples features, exits and options.** Every bar gets the direct scan for per-stock and futures strategies, but options
  and cross-sectional strategies, and whole-series feature checks, use sampled cuts. A leak touching few bars could slip through.
- **Options audits are shallower.** They run on both index instruments only, with up to 20 cuts each and no exit check, since exits are in the engine.
- **Intraday strategies were checked on random synthetic sessions,** which test logic but not real data.
- **The design was tuned on a separate seed before the run.** Early unit tests exposed weak spots, which were fixed before the study:
  this is recorded in the pre-registration. So the cheats are not an independent test of the audit: a new kind of cheat could
  still get through.
- **Survivorship, wrong costs, unrealistic fills and fragile parameters** are later items.
