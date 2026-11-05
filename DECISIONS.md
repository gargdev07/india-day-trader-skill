# Decisions

Newest first. Each records what was chosen, why, and what would reverse it.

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
