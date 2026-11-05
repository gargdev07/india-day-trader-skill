# Backtest validation

Can the tester be trusted? This file records the evidence, test by test. Synthetic results here say
something about the test procedure and **nothing about any real market or strategy**.

| Phase 1 item | state |
| --- | --- |
| 1. Known profitable strategy | **Tested: passes** |
| 2. Random strategy, no edge | **Tested: rejected** |
| 3. Deliberately losing strategy | **Tested: rejected** |
| Reproducible results | **Tested: identical** |
| 4. Look-ahead bias | Not tested yet |
| 5. Survivorship bias | Not tested yet |
| 6. Incorrect transaction costs | Not tested yet |
| 7. Unrealistic fills | Not tested yet |
| 8. Performance that vanishes with small parameter changes | Not tested yet |

**Gate A (research engine trustworthy) is not passed.** Items 4 to 8 are still open.

## Tester validation 1: planted edge, noise and a loser

- **Pre-registered:** `research/tester_validation/PREREGISTRATION.md`, committed in `a1e2ccd` before the run.
- **Run from:** clean commit `a1e2ccd`, on 2026-11-05: 10 scenarios × 30 seeds = 300 synthetic markets.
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
