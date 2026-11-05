# Work progress

Working log for the master continuation directive. **Implemented** means the code exists, **tested** means it was
run here, **independently verified** means someone other than the author checked it, and **blocked** gives the
blocker. Nothing in this log has been independently verified: the tests and reviews so far are mine.

## Release gates

| gate | state |
| --- | --- |
| A. Research engine trustworthy | **Not passed.** 3 of 8 synthetic items tested, plus reproducibility; `BACKTEST_VALIDATION.md` |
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

## Not created yet

`STRATEGY_STATUS.md`, `DATA_SOURCE_STATUS.md`, `PAPER_TRADING_STATUS.md`, `RISK_MANAGEMENT.md` and
`SEBI_COMPLIANCE_STATUS.md` come with the tasks that produce their evidence. The current facts are in
`research/LEADERBOARD.md`, `docs/DATA.md`, `docs/PAPER_BROKER.md` and the audit.

## Next task

**Phase 1, item 4: look-ahead bias.** Add a synthetic strategy that peeks at future prices, and check whether the
tester notices. The audit found that causality checks exist only as per-strategy unit tests, and that the research
stages do not run one. So the expected work is an automatic check in the gate: re-compute each signal on data truncated at
that bar, and reject on any difference. Pre-register it first, and confirm that it flags the peeking strategy and
clears the 34 real ones.
