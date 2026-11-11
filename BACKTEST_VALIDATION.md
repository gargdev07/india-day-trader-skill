# Backtest validation

Can the tester be trusted? This file records the evidence, test by test. Synthetic results here say
something about the test procedure and **nothing about any real market or strategy**.

| Phase 1 item | state |
| --- | --- |
| 1. Known profitable strategy | **Tested: passes** |
| 2. Random strategy, no edge | **Tested: rejected** |
| 3. Deliberately losing strategy | **Tested: rejected** |
| Reproducible results | **Tested: identical** |
| 4. Look-ahead bias | **Tested: all planted cheats caught.** The engine defects it found are repaired (engine 3) |
| 5. Survivorship bias | **Tested: a survivors-only dataset is caught** (new gate check, protocol v11). Stocks leaving the EQ series: **fixed** (protocol v15, engine 4) |
| 6. Incorrect transaction costs | **Tested: 14 of 14 planted cost faults caught** (new gate check, protocol v12). Options reconciled per order only |
| 7. Unrealistic fills | **Tested: 11 of 11 planted fill faults caught** (fill audit in the gate, protocol v13). Real data: 20 of 21 clean, F6 failed |
| 8. Performance that vanishes with small parameter changes | **Tested: a knife-edge strategy rejected on 10 of 10 seeds**, by the parameter-neighbour check alone |

**Gate A (research engine trustworthy): all eight items tested.** Every planted fault, cheat and trap was caught. One real-data criterion failed (F6, below): the engine sizes by money and risk, not by volume, so 5 of about 63,600 real trades exceed 1 % of the day's volume. The gate now rejects such trades, so the failure can only make it stricter. Options trades are now reconciled and fill-audited leg by leg (protocol v16, below).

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

## Engine repair: engine versions 2 and 3

- **Pre-registered:** `research/tester_validation/PREREGISTRATION_3_engine_repair.md`. Engine 2 was committed in `9a30fb1`, and
  engine 3 with an addendum in `e539442`. Both were committed before their re-runs.
- **Records:** engine 2 re-run E00102 to E00137, which is kept and failed. Engine 3 re-run E00138 to E00174, all from clean commit
  `e539442`. Comparison in `research/tester_validation/engine_repair_results.json`.
- **Re-run:** `python -m india_quant.research revise --root ../qdata`, then `python research/tester_validation/compare_engine.py`.

### What was repaired

| defect | repair |
| --- | --- |
| A monthly pick was dropped when its stock had no bar on the next rebalance date, a look-ahead | Kept; sold at the first open at or after that date. An order with no bar before it lapses |
| The last monthly rebalance never traded | It trades |
| A position the data could not finish let a second one open | The instrument stays busy |
| **Found by this task:** an option position whose leg left the stored 20 % strike band could never close; engine 1 discarded it and retried, another look-ahead | Engine 3 prices such a leg at intrinsic value at the planned exit |

### Engine 2 failed, and the check did not catch it

The engine 2 re-run is on record. Three options strategies lost about half their trades (103 to 55, 128 to 68, 128 to 68). **Criterion
R2 still reported 0 unexplained trades**, because it only asked that no trade came after a removed one, and an engine that stopped
trading an instrument passes that. I caught it by reading the counts. The cause was the option-band defect, which engine 1 had been
hiding by discarding and retrying. Engine 3 repaired it. Before engine 3 ran, R2 was tightened (a removal must also lie within 120 days of
the data's end) and R7 was added (no strategy may lose over 5 % of its trades without a cause).

### Engine 3: criteria

| id | criterion | result | |
| --- | --- | --- | --- |
| R1 | Regression tests | 22 in `tests/test_engine_repair.py` | pass |
| R2 | Every changed trade explained | **1 unexplained of about 66,000**, see below | **fail, as written** |
| R3 | Audit flags only the 5 `min_price` rules | Exactly those 5, `price scale` only; 0 engine flags | pass |
| R4 | Both synthetic validations still pass | Validation 1: T1 to T6 met with the same values. Validation 2: L1 to L5 met (35 of 35 cheats, 0 of 10 false alarms) | pass |
| R5 | No status moved, no holdout | 31 rejected, 3 research, 0 holdout records | pass |
| R6 | All 30 re-run from a clean commit | 30 of 30, from `e539442` | pass |
| R7 | No strategy loses over 5 % of trades without a cause | Largest loss 1.6 % (`opt_monthly_condor`, 2 of 128, both explained) | pass |

**The one unexplained trade.** `opt_tsmom_debit_spread`, BANKNIFTY, signal 2021-01-28. Both legs had left the stored band by the planned
exit on 18 Feb. Engine 3 priced them at intrinsic value that day, for −1.011 R. Engine 1 had waited until rows reappeared on 22 Feb, for
−1.003 R. So it is the engine 3 repair at work, but changed options trades had no category in R2. **R2 is recorded as failed, as written.**
It is not re-scored with a new category added after seeing the result.

### What moved

| strategy | trades, engine 1 to 3 | avg net R, engine 1 to 3 | why |
| --- | --- | --- | --- |
| rs_momentum | 490 to 510 | +0.114 to +0.148 | 19 picks restored, 2 final-rebalance trades |
| momentum_12_1 | 498 to 513 | +0.153 to +0.154 | 14 restored, 1 final rebalance |
| sector_momentum | 265 to 269 | +0.085 to +0.091 | 4 restored |
| opt_monthly_condor | 128 to 128 | −0.048 to −0.042 | 2 discarded positions kept, 2 retries gone |
| opt_bull_put_spread | 103 to 103 | +0.051 to +0.051 | 1 kept, 1 retry gone |
| opt_tsmom_debit_spread | 128 to 128 | −0.265 to −0.265 | 1 kept, 1 retry gone, 1 exit moved |
| high52_trend, reclaim_ma20 | 1 fewer each | under 0.001 | An overlapping position at the data's end |
| the other 21 | unchanged | unchanged | |

**No verdict moved because of the engine, and no status moved.** Two development verdicts did change, oversold and oversold_bounce from
PASS to FAIL, but only because the look-ahead check is now in the gate: their `min_price` rule reads adjusted price levels. Both were
already rejected.

**The rs_momentum jump is mostly not real.** 18 of its restored trades were held over 45 days, because the stock left the EQ series and
can only be sold when it returns, which is up to 391 days later for `SKYGOLD`. They add +21.9 R. **Without holds over 45 days its average is
+0.109 R**, about where it was. A monthly rule would have sold those within a month, in the other series, at prices this data does not
hold. The same split for momentum_12_1 gives +0.150 R, and for sector_momentum +0.085 R. rs_momentum's validation now fails only on PBO
(0.373 against 0.30), and these holds are part of why it got that close. **Its rejection stands.**

### What this shows and does not show

- **The audit found real defects, and they are repaired.** The engine no longer depends on future data in the ways found, and every changed
  trade but one is accounted for.
- **A weak acceptance check let a broken repair through.** That is a lesson about checks, and the reason R7 exists.
- **It does not show the engine has no other defects.** The options band issue was found by reading numbers, not by the audit.
- **Open:** a stock leaving the EQ series is held at a price this data cannot see. Measured in validation 4 below; not fixed.

## Tester validation 4: survivorship bias

Pre-registered in `research/tester_validation/PREREGISTRATION_4_survivorship.md`, committed (ab492b1) before the study ran.

**The problem.** Data holding only the stocks that survived makes strategies look better, and nothing inside such data shows it. It can
only be caught by comparing the data with an independent list of everything that traded. **Protocol v11** adds that as a development
check for cash-stock strategies: every EQ security the instrument master shows trading in the period must be a candidate. A dataset
with no master fails. It adds a way to fail and loosens nothing.

**The trap.** Synthetic markets of 160 stocks (seeds 3000 to 3004) where stocks fall 25 % in distress, then either fail (a 50 % gap,
five more sessions, then delisted) or recover 30 %. A dip buyer is judged on three views: point-in-time (failures included), survivors
only (failures removed, as a list of today's stocks would give it), and a control market where every distress recovers.

### Pre-registered criteria: V1 to V6 met

| id | criterion | result |
| --- | --- | --- |
| V1 | survivors_only flagged, 5 of 5 | **5 of 5** (35 to 51 missing securities each) |
| V2 | point_in_time and control not flagged, 0 of 10 | **0 of 10** |
| V3 | No position in a failing stock lost | **0 problems**: 4,887 signals checked, 108 positions held over the failure gap, 227 exits when the data ended |
| V4 | Repeats in a new process | **identical** |
| V5 | Real cash data clean, 13 of 13 | **13 of 13**: 2,662 master securities, 2,891 candidates, 0 missing, 215 ended in the period |
| V6 | Earlier validations still meet their criteria | **T1 to T6 and L1 to L5 met**, every number identical to the previous runs (code at 2869f7a; marked dirty only for documentation edits during the run) |

### The trap fools the performance checks

| view | average net R (5 seeds) | passed every performance check |
| --- | --- | --- |
| point in time | −0.13 (−0.25 to −0.08) | 0 of 5 |
| survivors only | **+0.20** (+0.17 to +0.27) | **2 of 5** |
| control (no failures) | +0.36 | 5 of 5 |

Removing the failed stocks turns a losing strategy into an apparently good one. On 2 seeds it passed every performance check
and only the survivorship check stopped it. On the other 3, a performance check failed too (parameter neighbours).

### Stocks that leave the EQ series: measured

The research data holds EQ-series prices only. A held stock that moves to BE, BZ or another series has no bars until it comes back,
and the trade is closed at a price the strategy could not have had. On engine 3, development period (`eq_gap_results.json`):

| | |
| --- | --- |
| trades held through a gap of more than 10 sessions | **82 of about 62,000** |
| their total | **+92.6 R**: the gaps flatter results |
| largest effect | rs_momentum +0.148 → +0.105 R without them; high52_trend +0.112 → +0.105; momentum_12_1 +0.154 → +0.147 |

No verdict moves: all 13 strategies are rejected either way. **Fixed later: see "EQ-series gap correction" below.**

### Limits

- **The master comes from the same NSE files as the research data.** It shows the data is complete against what NSE published,
  not against an outside record of delistings.
- **The check is about the universe, not prices.** A delisted stock's last trade may not be what holders finally got.
- **The trap is exaggerated on purpose.** Real failures are rarer and less tidy.

## Tester validation 5: incorrect transaction costs

Pre-registered in `research/tester_validation/PREREGISTRATION_5_costs.md`, committed (c9d81d2) before the study ran.

**The problem.** Every check works on net returns, so wrong costs make every check wrong, and nothing was checking them.
**Protocol v12** adds **costs reconcile** to the development gate for cash and futures strategies: an independent reference
(`india_quant/research/cost_check.py`, rates written out in its own code) re-prices every trade. It checks the segment, every order including
both legs of each futures roll, and that costs were subtracted. It adds a way to fail and loosens nothing.

### Pre-registered criteria: C1 to C9 met

| id | criterion | result |
| --- | --- | --- |
| C1 | Cost engine equals the reference on the sweep | **5,248 orders, 0 differences** (worst ₹1.3e-15) |
| C2 | Four orders worked by hand | **4 of 4** |
| C3 | Every planted fault that changes a cost is caught | **14 of 14** |
| C4 | No gate run leaves a changed trade unflagged | **none** |
| C5 | Correct costs reconcile clean | **every baseline and trap run** |
| C6 | Cost-only strategy fails with correct costs; no-costs fault flagged | **5 of 5; 5 of 5** |
| C7 | Repeats in a new process | **identical** |
| C8 | Real data reconciles | **21 of 21** cash and futures strategies, about 63,600 trades |
| C9 | Earlier validations still met | **T1 to T6, L1 to L5, V1 to V4**, every number unchanged |

### What caught each fault

| planted fault | sweep | synthetic cash trades changed, flagged | real futures (tsmom, turn of month) |
| --- | --- | --- | --- |
| intraday STT missing | yes | 2, yes | |
| delivery STT on sells only | yes | 1,509, yes | |
| stamp duty on both sides | yes | 1,509, yes | |
| GST not on the exchange fee | yes | 1,511, yes | |
| cash exchange rate a tenth (from 2024-10) | yes | 308, yes | |
| no DP charge | yes | 1,509, yes | |
| no SEBI fee | yes | 1,511, yes | 126 and 114, yes |
| no intraday brokerage cap | yes | 0 (no trade reached the cap) | |
| futures STT rise dated 6 months late | yes | | 14 and 12, yes |
| no futures stamp duty | yes | | 126 and 114, yes |
| no costs at all | yes | 1,511, yes | 126 and 114, yes |
| cash trades charged as delivery | no (engine fault) | 2, yes | |
| costs not subtracted | no (engine fault) | 1,511, yes | |
| futures roll orders not charged | no (engine fault) | | 83, yes; 0 (no rolls) |

The sweep catches table faults; only the trade reconciliation catches engine faults. Both are needed.

### The cost-only strategy

`syn_event` with a 0.4 % edge, seeds 5000 to 5004: +0.04 to +0.11 R before costs, −0.03 to +0.04 R after. **The calibration was less
clean than planned:** on 3 seeds it stayed slightly positive after costs, and on 2 it passed the development gate. Validation rejected it on
all 5 (C6 met as written). With the no-costs fault it passed every performance check on 1 seed, and the reconciliation flagged all 5.

### Limits

- **The reference uses the same published rates as the schedule.** It catches coding and table mistakes, not a wrong rate at the source;
  most rates are still graded `secondary`.
- **Options are reconciled per order (the sweep), not per trade.** Their records do not keep each leg's fill.
- **Not modelled, so not tested:** exercise and assignment STT, DP per scrip per day, rates before July 2020.

## Tester validation 6: unrealistic fills and fragile parameters

Pre-registered in `research/tester_validation/PREREGISTRATION_6_fills_and_fragility.md` (46a6881) before the run; `fill_results.json`.

**Protocol v13** adds **fills realistic** to the development gate for cash and futures. Every trade is checked against its own bars:
- the entry is the next open plus slippage;
- the exit is inside its bar and at its rule's price;
- no stop was held through;
- for stocks, both bars traded volume and the order is at most 1 % of it.

| id | criterion | result |
| --- | --- | --- |
| F1 | correct fills audit clean | every baseline and trap run |
| F2 | every run where a fault changed a trade is flagged | **all**: 0 missed, 0 unobservable |
| F3 | each fault caught | **8 of 8** cash faults (entry at the signal close, at the day's low, gap stop filled at the stop, timed exit at the day's high, no slippage, stops ignored, orders beyond volume, zero-volume fills) and **3 of 3** futures faults |
| F4 | impossible-fill trap flagged | **5 of 5** (it passed every performance check on 1 seed) |
| F5 | repeats | identical |
| F6 | real cash and futures fills clean, 21 of 21 | **FAILED: 20 of 21.** volatility_expansion has 5 trades over 1 % of the day's volume |
| P1 | knife-edge strategy fully passes on at most 1 of 10 seeds | **0 of 10.** It passed development on 10 of 10; only *parameter neighbours positive* stopped it (PBO did not) |
| P2 | earlier validations under v13 | T1 to T6, L1 to L5, V1 to V4, C1 to C7 met, numbers unchanged |

**Limits.** Fills are checked against daily bars: an intraday stop's exact price cannot be. The 1 % participation limit is a modelling
choice. Only one check stands between a knife-edge strategy and a pass.

## EQ-series gap correction (protocol v15, engine 4)

**The defect.** Research prices held the EQ series only. When a stock moved to BE (trade-for-trade), the engine saw no bars, so it
checked no stop and ran no timed exit until the stock came back to EQ, then judged the position at that price.

**Traced.** All 82 trades of the original measurement were reproduced on the unchanged code: 82 trades, +92.633 R
(`research/tester_validation/eq_gap_trades_original.json`). **Every one of them was tradable during its gap:** 82 of 82 traded in BE
throughout (the 7 ADANIENSOL trades as ADANITRANS, in 2021-22). None was a genuine suspension.

**The fix, smallest correct:**
- `india_quant.data.pipeline.process_exit_series` builds `processed/cash_exit_series_adjusted.parquet` from the validated NSE files: BE and
  BZ rows, symbols stitched across renames, prices adjusted with the corporate actions already confirmed for the EQ series. It runs
  offline; the 9 gaps with a split inside are adjusted at the split's date.
- The loader merges those days into each stock's bars as **exit-only** bars: not in the universe, so never a signal.
- The engine (`sim.ENGINE_VERSION = 4`) opens positions on EQ bars only, because BE / BZ are delivery-only, with no same-day exit.
  Stops, targets and exits are judged on the real BE prices.
- A timed exit counts NSE sessions. If it fell due on a day nothing traded in any series, it fills at the next real open, after any gap stop.
- Synthetic markets carry neither, so the synthetic validations are unchanged: 4 of 4 recorded runs re-run identically.

**Original against corrected** (`research/tester_validation/eq_series_revision.json`; originals kept, corrections recorded as revisions):

| | original | corrected |
| --- | --- | --- |
| the 82 trades | +92.633 R | 76 still occur: **+25.078 R**; 6 no longer occur (they summed +0.511 R) |
| trades held through a gap of more than 10 sessions with no trade in any series | 82 | **0**, in every cash strategy |
| rs_momentum | +0.148 R, fails PBO | +0.086 R, fails bootstrap and positive years |
| momentum_12_1 | +0.154 R | +0.176 R (development PASS; it has no validation grid) |
| lowvol_momentum | +0.191 R, fails PBO | +0.173 R, fails PBO |
| any development or validation verdict | | **unchanged**; no status moved; no holdout read |

All 17 cash strategies' trade lists changed (bars now include real BE days, which also enter their indicators), so all 17 were revised;
futures and options were not re-run. Regression tests: `tests/test_eq_series.py` (series transitions, entries refused on BE, stops
hit in BE, suspensions, overdue timed exits, delisting from BE, the loader merge).

**Report files.** Revision reports used to overwrite the previous revision's report of the same name. The originals are
restored; this revision's reports are in `research/reports/eq_series_v15/`, and later revisions add the record id to the name.

**Still open, separately:** a delisted stock is closed at its last traded price ("data ended"). That price traded, but a holder may have
received an exit offer or nothing; this is unchanged.

## Options leg-level accounting (protocol v16)

**Already correct before this change:**
- the engine filled, slipped and costed every leg separately;
- an entry needed every leg to trade at the open;
- strikes were picked with the strategy's `min_contracts` (100) traded on the decision session;
- the largest loss at expiry was computed from the legs;
- a naked short call was refused.

**What was missing:** the trade record kept only the net premium. A leg could not be audited, so options were outside the cost and
fill checks.

**Changed, without touching any trade's numbers:**
- each options trade carries `legs`, one record per contract position. Each record holds:
  - the contract id (the paper broker's), underlying, expiry (and expiry at exit if NSE re-dated it), strike, call/put, side and lot;
  - quantities ordered, filled and exited, open quantity and fill status;
  - entry and exit price, fill, slippage, date and time;
  - how the exit was priced, and contracts traded on the order's session and on the session before it;
  - every charge by component, and gross and net P&L.
- They are saved beside each trades file as `*_legs.csv.gz`; the trades file's columns are unchanged.
- `india_quant/research/options_check.py`:
  - `reconcile`: every expected leg, partial fills, unclosed legs (an unclosed short is named), leg values, gross, costs and net summing to
    the trade, each order's charges against the independent reference, and risk against the structure's largest loss;
  - `audit_fills`: entries at the contract's open plus slippage, and exits priced by their rule and inside the day's range;
  - `liquidity`: measured on the **session before each order**, reported only.
- The development gate's **fills realistic** and **costs reconcile** checks now apply to options leg by leg (added checks; nothing loosened).

**Defect fixed (latent):** the engine costed each leg on one lot whatever the leg's quantity, while P&L used the quantity. Every
strategy trades one lot a leg, so no result changed; a ratio structure would have had its costs undercounted.

**Evidence** (`research/tester_validation/options_legs_results.json`, development period, no holdout read):

| | |
| --- | --- |
| options strategies / trades / legs | 9 / 2,291 / 6,435 |
| trades identical to the recorded trades files, column by column | **9 of 9** |
| every previously recorded development check identical | **9 of 9** |
| leg reconciliation and leg fill audit | **0 problems** |
| liquidity flags (report only), of 9,972 orders | 40 below the strategy's `min_contracts` and over 1 % participation, 2 with no trade on the decision session; **all are exits** (far-from-the-money BANKNIFTY contracts, 2020-21); no entry flagged |

**Liquidity threshold, proposed, not adopted.** For options, the measurement reuses the strategy's own `min_contracts` and the research
gate's 1 % participation for cash. Making it a gate check would change no current verdict, since all flags are on exits and every options
strategy is already rejected. But an exit can never be refused, so a gate rule would need a different form (for example, a wider modelled
slippage when the decision session is thin). That is a decision for a separate, pre-registered change.

**Not measurable:** bid/ask spreads and market depth (NSE's end-of-day files carry neither). **Not modelled:** exchange margin (SPAN plus
exposure); research risk is the structure's largest loss at expiry, which is the cash a defined-risk structure can lose, not the margin
blocked. The paper broker's options support (Black-76 delta and vega limits, no naked shorts, 5 % participation) is unchanged.

## Execution-liquidity policy (protocol v17, engine 5)

Pre-registered and frozen before any effect was measured: `research/tester_validation/PREREGISTRATION_7_liquidity.md`, policy
`config/execution/liquidity.json` v1, baseline `liquidity_baseline.json` (commit 0dd37f2).

**Baseline, reconciled.**
- **Stocks:** 5 orders over 1 % of their own session's volume, on 3 trades, all `volatility_expansion` in GOLDBETA, a gold ETF in the
  stock universe. These are order-level flags. A decision-time cap would bind on one; the other two breach because volume fell on the
  order day itself.
- **Options:** 42 leg orders on 39 trades (31 distinct contract orders), **all exits**. These are leg-level flags: 40 were below
  `min_contracts`, and 2 had no trade in the decision session.
- **41 against 42:** "41" was an arithmetic slip in a progress message; 42 is the computed count.

**The policy, using only numbers the protocol already had:**
- **Participation:** 1 % (the fill gate's threshold since v13) of the median volume and traded value of the 20 completed sessions up to
  the decision. The 60-session lookback is reported as robustness.
- **Stock entries:** min(risk, capital, liquidity); below 1 share the entry is skipped and recorded.
- **Stock exits:** never blocked; filled up to the same trailing capacity, the rest at later opens with 10 bps (stress) slippage.
- **Options:** entries are unchanged, since strikes already need `min_contracts`, which is exactly 1 lot at 1 %.
  - A thin exit leg fills at the next session its contract trades, with 200 bps (stress) slippage, or settles at expiry at intrinsic value.
  - While a short is open, the long legs of the same type stay open with it, so legging never leaves a short uncovered.
- **No look-ahead:** no order uses its own session's volume (tests in `tests/test_liquidity.py`).

**Results** (`liquidity_revision.json`; originals kept, corrections recorded as revisions). 6 strategies were affected; the 11 other stock
strategies are identical, because no Rs 1 lakh entry reaches 1 % of trailing volume there.

| strategy | change | avg net R | net Rs | profit factor | max DD (R) | costs Rs | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| volatility_expansion | 2 entries capped, 3 exits split | -0.0410 to -0.0410 | -413,668 to -413,504 | 0.923 | 623.73 | 888,951 to 888,952 | FAIL (unchanged; fills realistic still fails) |
| opt_bull_put_spread | 3 late legs | +0.0505 to +0.0504 | 63,688 to 63,660 | 2.463 | 1.06 | 10,644 | development PASS; **validation FAIL to PASS** (below) |
| opt_monthly_condor | 13 late legs | -0.0419 to -0.0529 | -29,228 to -49,288 | 0.778 to 0.733 | 8.22 to 9.65 | 26,799 | FAIL (unchanged) |
| opt_straddle_low_iv | 15 late legs | -0.0358 to -0.0685 | -109,615 to -153,572 | 0.815 to 0.653 | 4.20 to 5.22 | 7,686 to 7,636 | FAIL (unchanged) |
| opt_tsmom_debit_spread | 13 late legs | -0.2649 to -0.2852 | -395,387 to -415,158 | 0.515 to 0.478 | 33.91 to 36.51 | 15,153 to 15,095 | FAIL (unchanged) |
| opt_tsmom_long_option | 9 late legs | -0.2612 to -0.2800 | -595,482 to -621,978 | 0.547 to 0.514 | 33.43 to 35.85 | 8,334 to 8,304 | FAIL (unchanged) |

**ESTIMATED execution-cost scenarios** (assumed slippage from the protocol's stress ladder; not measured) for these 6 are in
`liquidity_revision.json`. Every strategy gets worse from base to adverse to severe; opt_bull_put_spread falls from +0.050 to +0.041 to +0.002 R.

**The one verdict that changed.** opt_bull_put_spread's validation moved from FAIL to PASS only because PBO fell from 0.405 to 0.238.
- The base rules barely moved, but late fills shifted some grid variants by up to 0.004 R, and that reordered them.
- Its status stays **REJECTED**: a revision never moves a status.
- The flip shows how sensitive PBO is near its limit. It is not evidence of an edge, and under the severe cost scenario the strategy is
  close to zero (+0.002 R).

**Known tension.** A cap at the audit's own threshold, measured on past sessions, cannot guarantee the audit, because an order's own session can
trade less than its median. On synthetic markets with deliberately oversized orders the audit still flags 1,486 fills. On real Rs 1 lakh
trading it is GOLDBETA only. Not changed: the policy is frozen.

## PBO stability: opt_bull_put_spread (pre-registration 8)

Pre-registered before running (`PREREGISTRATION_8_pbo_stability.md`, commit 3f5f3b1); results in `pbo_stability.json`.
- **Data:** development data only.
- **Perturbations:** 117 per execution setting, in four families: block count (6 to 14), block boundaries (start moved 0 to 5 months),
  leaving one year out, and 100 seeded subsamples that each drop 10 % of signal dates.
- **Unchanged:** the strategy and the PBO computation.

| setting | PBO at protocol settings | share of perturbations at or under 0.30 | min / median / max |
| --- | --- | --- | --- |
| E4, no liquidity policy (what validation saw before) | 0.405 | 8.5 % | 0.087 / 0.488 / 0.770 |
| **base** (the revised verdict) | **0.238** | **43.6 %** | 0.075 / 0.318 / 0.671 |
| adverse (estimated) | 0.127 | 92.3 % | 0.020 / 0.186 / 0.548 |
| severe (estimated) | 0.127 | 100 % | 0.000 / 0.139 / 0.238 |
| control: synthetic planted edge | 0.127 | 100 % | 0.012 / 0.119 / 0.222 |
| control: synthetic no edge | 0.246 | 49.6 % | 0.087 / 0.301 / 0.575 |

**Reading, by the pre-registered rule: unstable.**
- Under the base costs the revised pass holds in only 44 % of perturbations, which is the same as the no-edge control (50 %).
- The protocol's 0.238 was one favourable draw. With 2024 left out it is 0.536; with 2021 left out it is 0.103.

**Why the stressed settings look "stable" without meaning an edge.** PBO measures whether the in-sample best variant stays good out of
sample, not whether anything makes money. Heavier slippage hurts some variants consistently more than others, which makes the ranking
predictable. Under the severe scenario PBO is always low, yet the strategy earns +0.002 R. A low PBO under stress is therefore not evidence.

**A wider finding about the gate.** The no-edge synthetic control scores 0.246 at the protocol's settings, below the 0.30 limit. PBO from a single
block configuration has wide sampling variation: here it ranges from 0.09 to 0.58 on the same no-edge market. The other validation checks still
reject that control, so PBO alone was never the barrier. But a pass or fail decided by PBO alone, as for the momentum family and this
strategy, is close to a coin toss near the limit.

**Effect.** None on any status: opt_bull_put_spread stays REJECTED, and the result does not support writing a new version for a holdout look.

## PBO as a distribution (pre-registration 9, protocol v18)

Pre-registered before running (`PREREGISTRATION_9_pbo_distribution.md`, commit c311833); results in `pbo_rule_results.json`.
- **S (current):** PBO at 10 blocks, at most 0.30.
- **D (candidate):** the median of the 117-value evaluation set of pre-registration 8, at most 0.30.
- **Test bed:** tester validation 1's 300 synthetic runs, rebuilt. S reproduced the recorded PBO on **300 of 300**.

| id | criterion | result |
| --- | --- | --- |
| A1 | full gate under D meets validation 1 | strong **28/30** (S: 26); zero, zero_thin, random_on_zero, random_on_edge **0/30**; loser 0 |
| A2 | no-edge runs pass PBO no more often under D | **28.3 %** against 31.1 % |
| A3 | edge runs pass PBO within 5 points | **59.2 %** against 60.8 % |
| A4 | S equals the recorded PBO | 300 of 300 |

**Adopted.** The improvement is modest: it reduces variance rather than changing what PBO can see.
- Excluding loser (which "passes" PBO in every run under both rules, because all its variants lose alike), no-edge false passes fall from 26 to 21 of 150.
- On planted edges, strong gains two full passes, while medium and strong_thin each lose one.

**Applied only to strategies registered after 2026-11-11** (`protocol.pbo.distribution_from`). All 38 existing strategies keep S, so no recorded
verdict can move. `india_quant.research.stats.pbo_distribution` reproduces the study's evaluation set exactly (`tests/test_pbo_rule.py`).
