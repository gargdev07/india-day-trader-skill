# Decisions

Newest first. Each records what was chosen, why, and what would reverse it.

## 2026-11-11: PBO is judged as a distribution, for new strategies only

**Decision.** Protocol v18 judges PBO by the median over a fixed 117-value evaluation set, for strategies registered after 2026-11-11.
**Why.** Pre-registration 9's four criteria were all met on the synthetic suite: fewer false passes, edges kept, and the recorded PBO reproduced
exactly. **Not retroactive.** Applying it to rejected strategies after seeing their results would be re-scoring. **Limit.** The gain is
modest (no-edge false passes 31 % to 28 %).

## 2026-11-11: opt_bull_put_spread's PBO pass is not relied on

**Decision.** No new version is pre-registered on the strength of the revised validation pass. **Why.** Pre-registered measurement 8 reads
unstable: under base costs the pass holds in 44 % of 117 evaluation perturbations, the same as a no-edge synthetic market (50 %).
**What would revisit it.** A protocol-level change to judge PBO by its distribution over perturbations rather than one configuration. That
would be pre-registered, tested first on the synthetic validation suite, and applied only to new strategy versions, never retroactively.

## 2026-11-11: The execution-liquidity policy reuses existing thresholds only

**Decision.** Policy v1 uses the protocol's own numbers: the 1 % fill-gate participation, the 20-session window, and the stress and info
slippage ladder. It was frozen before any effect was measured. **Why.** A threshold chosen after seeing returns would be tuned. **Cost.** The
cap equals the audit threshold, so a cap-bound order can still breach the audit when its own session trades below its median (seen in
GOLDBETA). **Reverse if.** Licensed historical order-book data allows calibration.

## 2026-11-11: opt_bull_put_spread stays REJECTED after its validation flipped

**Decision.** Its revised validation passes (PBO 0.238), but its status does not move. **Why.** A revision never moves a status, and the
flip came from a cost-model change to grid variants (at most 0.004 R), not from new evidence. Under the severe cost scenario it is +0.002 R.
**What would change it.** A new version, pre-registered, with PBO stability measured first, and its single holdout look.

## 2026-11-11: Options liquidity is reported, not judged

**Decision.** Options liquidity is measured on the session before each order and reported. It is not a gate check. **Why.** Every
flag is on an exit, and an exit can never be refused; a fair rule would change execution (slippage), not approval, and that change must be
pre-registered before anyone sees its effect. **Evidence.** 42 of 9,972 orders flagged, all exits; no current verdict depends on it.

## 2026-11-11: BE / BZ days are exit-only

**Decision.** A stock's BE and BZ trading days are real prices for a held position (stops, targets, exits), but never an entry, and a timed
exit counts NSE sessions. **Why.** BE and BZ are trade-for-trade: a holder can sell, but there is no same-day square-off, so an entry
there could not have its stop honoured that day. Every one of the 82 gap trades could in fact be sold during its gap, so treating the gap
as untradable was the error. **Effect.** No verdict changed.

## 2026-11-10: PBO stays at 0.30 after batch 2

**Decision.** lowvol_momentum, frog_in_pan and rs_momentum fail only PBO. The limit is not changed. **Why.** Changing a gate after
seeing which strategies it stops is what the directive forbids. Synthetic evidence also says PBO separates real edges from noise:
planted strong edges average 0.15, noise about 0.55. **What would revisit it.** A pre-registered methodology study on synthetic
markets, applied only to new strategy versions, with forward data as the test.

## 2026-11-10: F6 is recorded as failed, and sizing is left as it is

**Decision.** Five real trades (volatility_expansion) exceed 1 % of the day's volume. The criterion stays failed, and the engine is
not changed in this task. **Why.** The gate now rejects such trades, so the effect is only to make it stricter, and volume-aware
sizing changes every result, so it needs its own revision.

## 2026-11-10: Forward tracking of rejected strategies is evidence only

**Decision.** The daily run tracks the near-miss strategies on data from 2026-11-02, and never moves a status. **Why.** It is the only
data none of them was designed on. Promoting one on forward results would need a pre-registered rule first.

## 2026-11-10: Cost reconciliation is a gate check, not only a test

**Decision.** Protocol v12 re-prices every cash and futures trade inside the development gate, rather than relying on unit tests of the
cost table. **Why.** Two of the three planted engine faults (wrong segment, costs not subtracted) leave the cost table correct; only
re-pricing the trades catches them. **Cost.** Seconds per run. **Limit.** The reference shares the schedule's published rates.

## 2026-11-10: The trap's calibration miss is reported, not re-tuned

**Decision.** The cost-only strategy came out slightly profitable after costs on 3 of 5 seeds, against the calibration. It is reported as
measured; the edge is not re-tuned and re-run. **Why.** Changing the trap after seeing it is the same mistake as changing a criterion.

## 2026-11-10: EQ-series gaps are measured now and fixed later

**Decision.** Trades held through gaps in a stock's EQ-series data (82, +92.6 R) are counted and published, not repaired in this task.
**Why.** A repair needs every series in the processed data and changes every result, so it needs its own pre-registered revision.
No verdict depends on it now: all 13 cash strategies are rejected either way. **Reverse if.** A cash strategy comes close to passing:
then the repair comes first.

## 2026-11-09: A dataset with no instrument master fails the survivorship check

**Decision.** Protocol v11 rejects a cash dataset that cannot be compared with the instrument master, instead of skipping the check.
**Why.** Missing proof of completeness is not proof of completeness. **Cost.** Data without a master cannot be researched until one exists.

## 2026-11-09: A failed criterion stays failed

**Decision.** Engine 3's R2 failed on 1 trade of about 66,000, which inspection explains. It is recorded as failed, as written, and not
re-scored with a new category. **Why.** Adding a category after seeing the result is exactly what pre-registration exists to stop, and the
earlier failure of R2 showed how easily such a check can be wrong. **Effect.** None on any verdict.

## 2026-11-06: Engine 2's failed re-run is kept on record

**Decision.** The engine 2 re-run (E00102 to E00137) stays in the registry, beside engine 3's. **Why.** Deleting a bad run is hiding it.
Records carry `engine_version`, so nothing confuses the two.

## 2026-11-05: The audit stays strict; the engine gets repaired

**Decision.** When 9 real strategies were flagged because of engine behaviour, the audit was not given exceptions. The flags stand
on record, and the fix belongs in the engine, in a separate task. **Why.** Exempting them would hide a real look-ahead: RELINFRA
was the case that showed the "harmless" explanation was incomplete. **Cost.** Until the repair, a clean new strategy
can be flagged, so new research waits. **Reverse if.** Never for convenience; only if a flag is shown to be wrong.

## 2026-11-05: The look-ahead audit joins the development gate

**Decision.** Protocol v8 adds the audit as a development check. **Why.** 26 of 35 cheating runs passed every performance
check, so performance checks cannot do this job. It only adds a way to fail, and no earlier verdict moves. Runs recorded
before v8 did not have it, and their later audit records (E00068 to E00101) sit beside them.

## 2026-11-05: Judge through the real gate, separate from recording

**Decision.** Split `development` and `validation` into pure `judge_*` functions plus recording and status steps.
**Why.** A tester validation is worthless if it tests a copy of the gate. **Proof it is safe.** Four real strategies
re-judged after the split match their records exactly. **Alternative rejected.** Registering synthetic
strategies, which would mix them with real records.

## 2026-11-05: Synthetic strategies stay out of every real record

**Decision.** `syn_*` strategies are never registered or locked. They have their own log,
`research/tester_validation/experiments.jsonl`, and tests enforce this. **Why.** The directive requires it, and a
synthetic pass must never look like a real one.

## 2026-11-05: No gate changed after the synthetic results

**Decision.** The study showed the gate passes only 3 to 9 of 30 runs with a true edge near +0.05 R. All thresholds and
all real verdicts stay as they are. **Why.** The directive forbids loosening standards to make a strategy pass, and
a strict gate that misses small edges is a known cost, not a bug. **What would revisit it.** Phase 2's review of
methodology may separate "rejected" from "insufficient evidence". That changes labels, and any threshold change
would need a new protocol version and a recorded reason.

## 2026-11-05: Document files arrive with their evidence

**Decision.** The directive's status files that have no new evidence yet are not created as empty shells.
**Why.** An empty status file looks like work done. **Reverse if.** You would rather have all eight files now.
