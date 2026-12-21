# Work progress

Working log for the master continuation directive. **Implemented** means the code exists, **tested** means it was
run here, **independently verified** means someone other than the author checked it, and **blocked** gives the
blocker. Nothing in this log has been independently verified: the tests and reviews so far are mine.

## Release gates

| gate | state |
| --- | --- |
| A. Research engine trustworthy | **All 8 synthetic items tested; every planted fault caught.** One real-data criterion failed (F6: 5 of about 63,600 trades over 1 % of day volume), which the gate now rejects. Open: options trades are not checked trade by trade. `BACKTEST_VALIDATION.md` |
| B. Genuine strategy validated | **Not passed: 0 of 38.** Closest: lowvol_momentum, +0.19 R, fails PBO only. `STRATEGY_STATUS.md` |
| C. Paper infrastructure operational | **Built and tested end to end**: daily fetch, forward tracker, bridge to the paper broker, report, dashboard. Not scheduled; no strategy approved. `PAPER_TRADING_STATUS.md` |
| D. Genuine paper trading demonstrated | Blocked by B |
| E. Live-readiness review | Not started. Live trading stays disabled. `SEBI_COMPLIANCE_STATUS.md` |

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

## 2026-11-10: Items 7 and 8, research batch 2, live module, dashboard

- **Items 7 and 8**: fill audit in the gate (protocol v13); 11 of 11 fill faults caught; knife-edge strategy rejected 10 of 10. F6 failed (above).
- **Research batch 2** (protocol v14, pre-registered): lowvol_momentum, residual_momentum, low_volatility, frog_in_pan. All rejected.
- **Live module** `india_quant/live`: forward tracker (evidence only), bridge (approved strategies to the paper broker, reproduces the
  engine on 32 of 32 synthetic round trips), daily run with NSE fetch and reports; forward period in the loaders.
- **Dashboard** `dashboard/app.py` (Streamlit, read-only, localhost) and a Docker image definition. **The image was not built here**:
  Docker Desktop was not running.
- **Research-assistant skill** `trader-research` (read-only summaries of the records).
- Forward data ingested to 2026-11-09. The stale "tracked forward" claims in three docs are corrected.

## 2026-11-11: EQ-series gap finding closed; execution findings audited

- **EQ-series gaps fixed** (protocol v15, engine 4): BE / BZ days as exit-only bars, entries on EQ only, session-counted timed exits.
  The 82 trades: +92.633 R to +25.078 R; no trade is held through a no-trade gap now. 17 cash strategies revised, no verdict changed.
- **Options leg accounting**: legs are filled, slipped and costed one by one inside the engine. Missing: each leg's fill and contracts in
  the trade record, so options cannot be reconciled or fill-audited trade by trade.
- **Liquidity sizing**: cash and futures size by money and risk only. The gate flags cash orders over 1 % of day volume (5 trades,
  volatility_expansion), and the paper risk engine refuses orders over 5 %. Options trade one lot with at least 1 contract traded,
  without a participation cap.

## 2026-11-11: Options leg-level accounting (protocol v16)

- Every options trade records its legs, saved as `*_legs.csv.gz` beside the trades file. Fills realistic and costs reconcile now
  cover options leg by leg. Liquidity is measured on the session before each order and reported only.
- 2,291 options trades re-run: identical to the records, every recorded check identical, 0 leg problems; 42 liquidity flags, all exits.
- Latent defect fixed: legs larger than one lot were costed on one lot (no strategy used such a leg).
- Files: `india_quant/options/sim.py`, `india_quant/research/options_check.py` (new), `india_quant/research/runner.py`,
  `config/research/protocol.json`, `research/protocol_lock.json`, `research/tester_validation/verify_options_legs.py` (new),
  `options_legs_results.json` (new), `tests/test_options_legs.py` (new, 19 tests).

## 2026-11-11: Execution-liquidity policy (protocol v17, engine 5)

- Baseline reconciled (`liquidity_baseline.json`); policy frozen and pre-registered before measuring (`PREREGISTRATION_7_liquidity.md`).
- `india_quant/liquidity.py` is the one implementation for the backtest and the paper bridge. Stock entries are capped by trailing
  volume and value; stock exits are carried, never blocked; thin option legs fill late with their hedges kept.
- 6 strategies affected and revised; 11 stock strategies identical. One verdict changed: opt_bull_put_spread validation now passes
  (PBO 0.405 to 0.238). Its status stays REJECTED, and the decision is the owner's.
- Bug fixed on the way: options leg files could not hold the optional late-fill fields.

## 2026-11-11: PBO stability measured (pre-registration 8)

- opt_bull_put_spread: **unstable**. The revised PBO pass holds in 44 % of 117 perturbations under base costs (no-edge control: 50 %).
  It stays REJECTED, and no new version is warranted on this evidence.
- Gate finding: PBO from one block configuration varies widely (no-edge control 0.09 to 0.58, 0.246 at protocol settings).
- Files: `research/tester_validation/PREREGISTRATION_8_pbo_stability.md`, `run_pbo_stability.py`, `pbo_stability.json`; docs.

## 2026-11-11: PBO as a distribution adopted (pre-registration 9, protocol v18)

- On the 300 synthetic runs, all four pre-registered criteria were met. The rule applies to strategies registered after 2026-11-11 only.
- Files: `india_quant/research/stats.py` (`pbo_distribution`), `india_quant/research/runner.py` (`pbo_rule`), `config/research/protocol.json`,
  `research/protocol_lock.json`, `research/tester_validation/PREREGISTRATION_9_pbo_distribution.md`, `run_pbo_rule.py`,
  `pbo_rule_results.json`, `tests/test_pbo_rule.py` (6 tests).

## Next task

**Forward evidence, not more backtests.** Schedule the daily run so forward data accumulates on the near-miss strategies. Any new
strategy idea is registered after 2026-11-11, so it is judged with the distribution PBO and the execution-liquidity policy from the start.


### 2026-12-21 - INDIA QUANT terminal v3

- Rebuilt the primary operations terminal around a chart workspace, watchlist, release panel and strategy gallery; restored INDIA QUANT branding. The optional Streamlit research page links to the terminal.
- All 51 registered research versions and three runtime candidates now expose exact source implementation, parameters and source fingerprints in the strategy inspector.
- Added a persistent, fail-closed monthly simulated entry pause, separate from the original paper kill switch. Exits and accounting stay enabled; paused sessions are excluded from release evidence.
- Focused regression suite: 45 passed. No live orders, broker login, synthetic evidence, or new bulk data download. No strategy promotion or new performance claims in this pass.
- Run `python -m india_quant.ops dashboard --port 8765` from the repository and open http://127.0.0.1:8765. Restart an older terminal process to load the API changes.
- Outstanding: prospective paper evidence, independent validation and authenticated broker account/route checks; real-money execution stays locked.


### 2026-12-21 - Readiness and benchmark audit

- Added explicit start confirmation, read-only refresh, dated last-close fallback, superseded version display, and release workstream/strategy failure triage. 16 focused tests passed.
- Audit: 20/24 latest development failures are nonpositive; six legacy validation failures are solely PBO. Existing protocol v22 already calibrates PBO for newly registered versions. No approval gate improperly lowered.
- New fixed intraday relative-strength rule implemented and preregistered; full historical report absent after execution review blocked unexpected external telemetry. No promotion. See `research/reports/readiness_gate_comparison_2026-12-21.md`.


### 2026-12-21 - Account replay and broker stream reducer

- Current corrected trade artifacts for the five PBO candidates are identified (E00477, E00495, E00508, E00530, E00538), with a frozen development-window portfolio replay and matched ETF comparator. Entry-date raw-unit sizing distinguishes adjusted prices from actual whole-share sizing. This remains a development diagnostic: corporate-action entitlement and real fills are not verified.
- Portfolio replay tests: 30 passed. Full replay was blocked by execution review for unsolicited external Visual Studio telemetry; no new result exists. No permission was granted for telemetry.
- Offline Kotak order update reducer implemented; refuses unknown and contradictory messages and requires stable account snapshots after reconnect. Actual authenticated order transport is still absent. No real orders or research promotion.
- Combined focused regression: 97 passed before the journal addition; broker/account/recovery suite after the field-filtered replay journal addition: 56 passed. No authenticated broker connection used. No new portfolio or intraday report produced.
