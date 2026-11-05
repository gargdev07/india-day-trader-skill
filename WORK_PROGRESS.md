# Work progress

Working log for the master continuation directive. **Implemented** means the code exists, **tested** means it was
run here, **independently verified** means someone other than the author checked it, and **blocked** gives the
blocker. Nothing in this log has been independently verified: the tests and reviews so far are mine.

## Release gates

| gate | state |
| --- | --- |
| A. Research engine trustworthy | **Not passed.** 4 of 8 synthetic items tested, plus reproducibility; engine defects found under item 4 are open; `BACKTEST_VALIDATION.md` |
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

## Not created yet

`STRATEGY_STATUS.md`, `DATA_SOURCE_STATUS.md`, `PAPER_TRADING_STATUS.md`, `RISK_MANAGEMENT.md` and
`SEBI_COMPLIANCE_STATUS.md` come with the tasks that produce their evidence. The current facts are in
`research/LEADERBOARD.md`, `docs/DATA.md`, `docs/PAPER_BROKER.md` and the audit.

## Next task

**Repair the engine defects found by the look-ahead audit, then measure their effect.** In `strategy/sim.py`, `futures/sim.py`
and `options/sim.py`: a monthly pick is no longer dropped for lacking a bar on the next rebalance date; an unfinished position
keeps its instrument busy; the final rebalance runs. Pre-register the repair, re-run every recorded strategy through the
data-revision path, and report which numbers move. The audit should then flag only the five `min_price` rules, which are
locked rejected strategies and stay as they are. Then Phase 1, item 5, survivorship bias.
