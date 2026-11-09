# Work progress

Working log for the master continuation directive. **Implemented** means the code exists, **tested** means it was
run here, **independently verified** means someone other than the author checked it, and **blocked** gives the
blocker. Nothing in this log has been independently verified: the tests and reviews so far are mine.

## Release gates

| gate | state |
| --- | --- |
| A. Research engine trustworthy | **Not passed.** 6 of 8 synthetic items tested, plus reproducibility; engine 3 repairs item 4's defects; survivorship (v11) and cost reconciliation (v12) join the gate; `BACKTEST_VALIDATION.md` |
| B. Genuine strategy validated | Not passed: 0 of 30 daily strategies |
| C. Paper infrastructure operational | Not passed: paper broker built but not connected |
| D. Genuine paper trading demonstrated | Blocked by B and C |
| E. Live-readiness review | Not started. Live trading stays disabled |

## 2026-11-05: Phase 0 audit and Phase 1, first task

**Task.** Verify the repository against the November 5 report, then test whether the gate can pass a known winner,
reject noise and a loser, and reproduce itself.

**Files changed**

| file | change |
| --- | --- |
| `docs/REPOSITORY_AUDIT_2026-11-05.md` | New: the audit |
| `india_quant/research/runner.py` | Judging moved into `judge_development` and `judge_validation`, with no side effects; `variant_of`, `variants_for` |
| `india_quant/research/synthetic.py` | New: markets with a known truth; two strategies kept out of the registry |
| `research/tester_validation/PREREGISTRATION.md` | New: criteria, committed before the run |
| `research/tester_validation/run_study.py` | New: the study, and the refactor check |
| `research/tester_validation/results.json`, `experiments.jsonl` | New: results and 300 hash-chained records |
| `tests/test_tester_validation.py` | New: 17 tests, plus 1 checking the recorded results |
| `pyproject.toml` | Declares `numpy`, which research already used |
| `BACKTEST_VALIDATION.md`, `WORK_PROGRESS.md`, `DECISIONS.md` | New |

**Status**

| item | state | evidence |
| --- | --- | --- |
| Report's counts | Tested: confirmed | 348 tests here and in a fresh clone; 13 skills; 34 strategies; 67 records |
| Refactor changes nothing | Tested | 4 real strategies re-judged, development period only: checks and 1,028 trades identical to the records |
| Planted edge passes | Tested | 26 of 30 (required 24) |
| Noise rejected | Tested | 0 of 120 across four scenarios |
| Loser rejected | Tested | 0 of 30 |
| Reproducible | Tested | 10 of 10 repeats identical |
| Real results unaffected | Tested | Still 67 records, chain intact; no status changed; holdout unused |

**Limits.** See `BACKTEST_VALIDATION.md`. Mainly: 30 seeds is few, a simple market with a clean edge, cash stocks
only, and no test of lucky noise at low cost or of picking the best of many variants.

**Finding.** The gate rejects most real edges near +0.05 R (3 to 9 of 30 pass). Rejections at that size mean an
edge was not confirmed, not that none exists.

## 2026-11-05: Phase 1, item 4, look-ahead bias

**Task.** Does the tester catch a strategy that reads the future?

**Files changed**

| file | change |
| --- | --- |
| `india_quant/research/causality.py` | New: the look-ahead audit |
| `india_quant/research/runner.py` | The development gate runs the audit |
| `india_quant/research/synthetic.py` | 7 planted cheats; `syn_random` no longer seeds from a price; `intraday_sessions` |
| `india_quant/research/experiments.py` | Study output files do not count as an uncommitted tree |
| `config/research/protocol.json`, `research/protocol_lock.json` | Protocol v8 |
| `research/tester_validation/PREREGISTRATION_2_lookahead.md`, `run_lookahead.py` | New: criteria, committed before the run, and the study |
| `research/tester_validation/lookahead_results.json`, `lookahead_experiments.jsonl` | New: results and 45 records |
| `research/tester_validation/results.json`, `experiments.jsonl` | Validation 1 re-run |
| `research/experiments.jsonl`, `research/LEADERBOARD.md` | 34 audit records, E00068 to E00101 |
| `tests/test_look_ahead.py`, `tests/test_tester_validation.py` | New tests |

**Status**

| item | state | evidence |
| --- | --- | --- |
| Cheats caught | Tested | 35 of 35, and 26 of them had passed every performance check |
| No false alarm on clean controls | Tested | 0 of 10 |
| Engine peek caught | Tested | 21 differences, against 0 on the real engine |
| Real strategies audited | Tested | 34 of 34: 20 clean, 14 flagged |
| Real findings investigated | Tested for cash; futures and options flags read the same but were not traced one by one | `BACKTEST_VALIDATION.md` |
| Validation 1 still passes with the audit in the gate | Tested | Same values on all six criteria |

**Finding.** The engine has a real look-ahead: monthly picks are dropped when the stock has no bar on the next rebalance
date (2 % to 4 % of trades). Five scanner rules read adjusted price levels through `min_price`. Neither can turn a rejection into
a pass by itself, and the first may be flattering three results. No rule, lock or status changed.

## 2026-11-06 to 09: Engine repair, versions 2 and 3

**Task.** Repair the engine defects the look-ahead audit found, and measure what moves.

**Files changed**

| file | change |
| --- | --- |
| `india_quant/strategy/sim.py` | Engine 3: monthly picks no longer need a bar on the next rebalance date; the last rebalance trades; an unfinished position keeps its stock busy; `opens`, `ENGINE_VERSION` |
| `india_quant/futures/sim.py` | An unfinished position keeps its instrument busy |
| `india_quant/options/sim.py` | The same rule, `UNFINISHED`; a leg outside the stored strike band is priced at intrinsic value at the planned exit |
| `india_quant/research/runner.py` | Records carry `engine_version`; a revision re-runs on a new engine and reports the performance verdict apart from the audit |
| `config/research/protocol.json`, `research/protocol_lock.json` | Protocol v9, then v10 |
| `research/tester_validation/PREREGISTRATION_3_engine_repair.md`, `compare_engine.py` | Criteria with an addendum, both committed before their runs, and the trade-by-trade check |
| `research/experiments.jsonl` and reports | Engine 2 re-run (kept, failed) and engine 3 re-run |
| `tests/test_engine_repair.py` | New: 22 tests |

**Status**

| item | state | evidence |
| --- | --- | --- |
| Repairs work as designed | Tested | 22 regression tests |
| Engine 2 | **Failed**: options lost half their trades; R2 did not catch it | Records E00102 to E00137, kept |
| Engine 3 changed trades explained | Tested: 1 of about 66,000 unexplained, so R2 fails as written | `engine_repair_results.json` |
| Audit flags only the `min_price` rules | Tested | 5 of 30, `price scale` only |
| Synthetic validations still pass | Tested | Both re-run on engine 3 |
| No verdict moved by the engine; no status moved; no holdout | Tested | Leaderboard, status file, registry |

**Finding.** rs_momentum's rise from +0.114 to +0.148 R comes mostly from holds over 45 days on stocks that left the EQ series. Without
them it is +0.109 R. Those trades cannot be priced properly from EQ-only data.

## 2026-11-09 to 10: Phase 1, item 5, survivorship bias

**Task.** Show the tester catches a survivors-only dataset, and measure trades held through gaps in EQ-series data.

**Files changed**

| file | change |
| --- | --- |
| `india_quant/research/survivorship.py` | New: the check, every master security that traded in the period must be a candidate |
| `india_quant/research/data.py` | `Dataset.candidates`, `Dataset.master`; the loader fills them from the cash parquet and `instruments_cash.parquet` |
| `india_quant/research/runner.py` | The check joins the development gate for cash strategies; a revision's performance verdict leaves it out |
| `india_quant/research/synthetic.py` | Distress, failure and delisting (off by default, drawn last, so earlier markets are unchanged); `survivors_only`, `SynDip` |
| `config/research/protocol.json`, `research/protocol_lock.json` | Protocol v11 |
| `research/tester_validation/PREREGISTRATION_4_survivorship.md`, `run_survivorship.py` | Criteria, committed before the run, and the study, real check and gap count |
| `research/tester_validation/survivorship_*`, `eq_gap_results.json`, `research/experiments.jsonl` | Results; 13 real survivorship records |
| `tests/test_survivorship.py` | New: 15 tests |

**Status**

| item | state | evidence |
| --- | --- | --- |
| Survivors-only data caught | Tested: 5 of 5 | `survivorship_results.json` V1 |
| No false flags | Tested: 0 of 10 | V2 |
| No position in a failing stock lost | Tested: 0 problems in 4,887 signals | V3 |
| Real data complete against the master | Tested: 13 of 13 clean, 0 of 2,662 missing | registry, `survivorship_check` records |
| EQ-series gaps | **Measured, not fixed**: 82 trades, +92.6 R | `eq_gap_results.json` |
| No verdict or status moved; no holdout | Tested | registry, status file |

**Finding.** The survivors-only trap passed every performance check on 2 of 5 seeds (+0.20 R against −0.13 R with the failures).
Only the new check caught those two.

## 2026-11-10: Phase 1, item 6, incorrect transaction costs

**Task.** Show the tester catches wrong costs: a wrong or missing rate, a wrong segment, missing orders, costs not subtracted.

**Files changed**

| file | change |
| --- | --- |
| `india_quant/research/cost_check.py` | New: independent cost reference, trade reconciliation, sweep |
| `india_quant/research/runner.py` | **costs reconcile** joins the development gate for cash and futures; a revision's performance verdict leaves it out |
| `config/research/protocol.json`, `research/protocol_lock.json` | Protocol v12 |
| `research/tester_validation/PREREGISTRATION_5_costs.md`, `run_costs.py` | Criteria, committed before the run; fault study and real reconciliation |
| `research/tester_validation/cost_*`, `research/experiments.jsonl` | Results; 21 real reconciliation records |
| `tests/test_cost_check.py` | New: 12 tests |

**Status**

| item | state | evidence |
| --- | --- | --- |
| Cost engine equals the reference | Tested: 5,248 orders, 4 hand examples | `cost_results.json` C1, C2 |
| Planted faults caught | Tested: 14 of 14 | C3, C4 |
| Real cash and futures costs reconcile | Tested: 21 of 21 | registry, `cost_reconciliation` records |
| Earlier validations unchanged | Tested | C9 |
| Options per-trade reconciliation | **Not done**: records lack leg fills | |
| No verdict or status moved; no holdout | Tested | registry, status file |

## Not created yet

`STRATEGY_STATUS.md`, `DATA_SOURCE_STATUS.md`, `PAPER_TRADING_STATUS.md`, `RISK_MANAGEMENT.md` and
`SEBI_COMPLIANCE_STATUS.md` come with the tasks that produce their evidence. The current facts are in
`research/LEADERBOARD.md`, `docs/DATA.md`, `docs/PAPER_BROKER.md` and the audit.

## Next task

**Phase 1, item 7: unrealistic fills.** Plant fills the market could not give: an entry at a price the bar never traded, a stop filled
better than the gap open, a fill on a day with no volume, an order larger than the day's volume allows. Then check that the tester flags each one, and
that real trades never fill outside their bar's range. Still open: options per-trade cost reconciliation, and pricing stocks that leave the EQ series.
