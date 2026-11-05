# Tester validation 2: look-ahead bias

Written and committed on 2026-11-05 **before this study was run**. Phase 1, item 4 of the master directive.

**The question.** If a strategy uses information from the future, does the tester catch it? Validation 1 could not
answer this: a peeking strategy looks like a great strategy. Until now the research stages ran no such check,
and causality was tested only by unit tests written strategy by strategy.

## What changes in the gate

Protocol v8 adds one check to the development gate: **no look-ahead**. It is an addition and loosens nothing.
A strategy that fails it fails development, however good its numbers. `india_quant/research/causality.py` does
the audit, on data the strategy would have had:

| test | how it works | what it catches |
| --- | --- | --- |
| Truncation of features | Recompute features on data cut at a bar; the values up to the cut must match | Centred windows, whole-series statistics |
| Truncation of signals | Recompute the signal at the cut, on bars and context ending there | Direct reads of later bars or later context |
| Direct scan | At **every** bar in the period, call the signal rule with bars and context ending there | A peek that only removes trades, which leaves no trace on signal days |
| Truncation of exits | Recompute the exit rule at the cut, during a held position | A clean entry with a peeking exit |
| Guarded option chain | Reading a chain date after the cut raises an error | Options strategies reading later quotes |
| Price scale, cash stocks | Halve all prices; signal and stop must scale | Absolute price levels, which adjusted prices make depend on future splits |
| Price shift, futures | Add a constant to adjusted prices; signals must not change | Dependence on later rolls |
| Engine prefix | Trades finished before a cut, on either version of the data, must match on the other | The simulation engine peeking |
| Intraday sessions | Recompute on a session cut at each sampled bar | Intraday rules reading later bars |

**Sampling** (fixed, seed 20261105). 40 instruments, 8 random cuts each, and up to 12 cuts at bars where a signal
fired, because a peek that only matters on signal days is otherwise easy to miss. Cross-sectional strategies use up to
10 rebalance dates and 60 stocks. Eight engine prefix cuts.

**How the design changed before the study ran.** First unit tests on a separate seed showed that random sampling missed the
filter cheat and that a one-way engine comparison missed a planted engine peek. So the direct scan and the two-way
comparison were added. The same tests showed that `syn_random` seeded its coin flips from a price, which the audit
rightly flagged, so it now seeds from volume. That changes validation 1's coin-flip scenarios, so validation 1 is re-run after
this study; its first results stay in git history at `43eaa70`.

## The planted cheats (never registered)

Run on zero-edge markets, seeds 2000 to 2004, so any profit can only come from the cheat.

| id | cheat |
| --- | --- |
| syn_peek_feature | A feature array holding the next 5 sessions' return; buys when it is positive |
| syn_peek_bars | Signal code reads tomorrow's bar directly, when one exists |
| syn_peek_context | Reads tomorrow's value of the market index from the context |
| syn_peek_filter | A real volume signal, skipped when tomorrow falls: it leaves no trace on signal days |
| syn_peek_exit | A clean volume entry; exits the day before a fall |
| syn_peek_global | A volume z-score using the mean and spread of the whole series, the subtle common mistake |
| syn_peek_cross | A monthly cross-sectional rank on the next 21 sessions' return |

Two clean controls, on the same seeds: `syn_event` and `syn_random`.

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| L1 | Every cheat is flagged | 5 of 5 seeds, for each of the 7 |
| L2 | No false alarm on the clean controls | 0 of 10 runs flagged |
| L3 | Every cheat fails the development gate through this check | 35 of 35 |
| L4 | A planted engine peek is flagged by the engine prefix test, and the unmodified engine is not | yes, on one market |
| L5 | The audit repeats exactly | identical on a repeat, in a new process |
| L6 | Each of the 34 real strategies is audited, with every run recorded | 34 of 34 audited |

**On real strategies, a flag is a finding, not a failure of L6.** It gets investigated and reported as a real leak or a false
alarm. No rule or locked strategy is changed in this task, and no status moves: all 31 rejected stay rejected.

The 4 intraday strategies are audited on synthetic 5-minute sessions, since the check is on logic. The 30 daily ones use
development-period data only, and this audit reports no P&L.

Reported without a pass mark: how many cheats pass the performance gates alone. I expect most of them to, which is
why this check is needed.

## Limits, known in advance

- It can only see leaks that show up in the data it cuts. **It cannot see hindsight built into the rules**: a
  parameter tuned on past results, a hard-coded list of good dates, or a strategy chosen because it worked. That is
  what pre-registration and the holdout are for.
- It samples. A leak touching very few bars could slip through.
- Survivorship bias, wrong costs, unrealistic fills and fragile parameters are later items.
- Passing this audit says a strategy does not visibly peek. It says nothing about whether it makes money.
