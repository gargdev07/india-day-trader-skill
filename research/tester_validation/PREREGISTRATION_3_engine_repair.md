# Engine repair: the defects found by the look-ahead audit

Written and committed on 2026-11-06 **before the re-run**. Nothing below changes after seeing a result.

**Why.** The look-ahead audit (`BACKTEST_VALIDATION.md`) found engine defects. While they stand, the gate can flag a clean
strategy, and three monthly strategies' results may be flattered. No strategy rule, parameter, gate or threshold changes here.

## The repair (engine version 2)

| defect | before | after | files |
| --- | --- | --- | --- |
| Monthly pick with no bar on the next rebalance date | Silently dropped, unless the stock's data was known to end early. That decision uses the future, and can hide losses on suspended stocks | Kept. Sold at the open of the first bar at or after that date | `strategy/sim.py` |
| Pick that cannot trade before the next rebalance | Not separately handled | No trade: the order lapses, and this is known at the time | `strategy/sim.py` |
| Last monthly rebalance | Never traded, because it needs a following date | Trades. Held until its stop or the end of the data | `strategy/sim.py` |
| Position the data cannot finish | Forgotten, so a later signal could open a second position on the same instrument | Keeps the instrument busy to the end of the data | `strategy/sim.py`, `futures/sim.py`, `options/sim.py` |

**A known effect, stated in advance.** The engine's existing rule stays: a trade the data cannot finish is not counted. So in the
last month, picks that hit their stop count and picks still open do not, which tilts that one month's picks down. The
audit needs this rule to be consistent. Period-end marking is left for the Phase 2 methodology review.

The direction of the overall effect is **unknown in advance.** Restored picks include suspended stocks, which may be
losers, and the removed overlaps are few.

## The re-run

Every strategy with a recorded development or reference run (30) goes through the revision path: same rules, same gates,
same data, engine version 2, plus the look-ahead audit now in the gate. Validation runs where a staged strategy passes the
performance checks. Records carry `engine_version`, and the earlier ones stay. **A revision never moves a status.** A changed
verdict is reported as your decision. No holdout is run.

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| R1 | Regression tests for each repair | all pass (`tests/test_engine_repair.py`) |
| R2 | **Every changed trade is explained** by a repair, by comparing old and new trade files | 0 unexplained |
| R3 | The audit on the 30 daily strategies | 0 engine flags. The only flags left are `price scale` on the 5 `min_price` rules |
| R4 | Both synthetic validations, re-run on the repaired engine | every existing criterion still met (T1 to T6, L1 to L5) |
| R5 | No status moved and no holdout run | 31 rejected, 3 research, 0 holdout records |
| R6 | All 30 re-run and recorded, from a clean commit | 30 of 30 |

If R2 or R3 fails, the failure is reported as a finding and is not patched in the audit. The explanation checks in R2:

- **Per-stock, futures, options:** a removed trade must have been opened after a position the data could not finish,
  which means no trade on that instrument remains after it, and nothing may be added or changed.
- **Monthly strategies:** an added or changed trade must be on the final rebalance, or its stock must have no bar on the next
  rebalance date. A removed trade must be a pick whose order now lapses, or one opened after an unfinished position.

## Limits, known in advance

- This repairs the defects the audit found. It does not show that the engine has no others.
- Five `min_price` rules stay as they are: they are locked and rejected, so a corrected rule would need a new version.
- Suspended stocks restored by this repair sell at the first open after they resume, which may be far from fair, and
  survivorship in general is the next item.
