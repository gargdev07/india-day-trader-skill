# Repository audit, 5 November 2026

Phase 0 of the master continuation directive. Everything here was checked against the code
and by running it; the November 5 report was the claim being tested, not the source.

## Verified against the report

| claim | how checked | result |
| --- | --- | --- |
| Commit `0432312` and the note fix | `git cat-file`, `git diff 0432312 37abe8b` | Present. The note fix `37abe8b` changes only `research/DATA_REVISION_RESULTS.md`. `HEAD` equalled `origin/main` |
| 348 tests pass | `python -m unittest discover -s tests`, here and in a fresh clone of GitHub | **348 passed, 0 failed, in both** |
| 13 skills | `trader-*` folders, each with `SKILL.md` and code | 13. The 13 copies in `~/.claude/skills` are byte-identical to the repository |
| 34 strategies | `python -m india_quant.strategy list`, `check` | 34: 31 REJECTED and 3 RESEARCH; all match the lock |
| 67 experiment records | `python -m india_quant.research verify` | 67, hash chain intact, none from a dirty tree |
| Holdout unused | Records of kind `holdout` and `holdout_opened` | 0 and 0 |
| Live trading off | `grep LIVE_TRADING_ENABLED` | `False` in `india_quant/safety.py:10`, `trader-broker/ticket.py:56`, `trader-risk/check.py:83` |
| Current data is what was tested | sha256 of the processed files | Match the fingerprints in E00054 (cash) and E00036 (futures) |

No figure in the report was found to be wrong on these checks.

## Architecture as it actually is

There are three separate pathways. **They do not connect to each other.**

```
RESEARCH  NSE files -> data/ (raw, validated, processed) -> research/data.py -> strategy/ or futures/ or options/
          -> sim -> stats -> gates (research/runner.py) -> experiments.jsonl, reports, status      WORKS

SKILLS    Yahoo, NSE, Google -> trader-scanner -> news -> entry -> exit -> timemachine -> budget -> risk
          -> trader-broker (dry-run tickets; Kite MCP call arguments for a person to approve)      WORKS

PAPER     OrderRequest -> paper/broker.py -> risk/engine.py -> ledger; quotes -> matching -> fills   WORKS
          Called only by tests/test_paper.py and research/paper_e2e_phase6.py                       NOT CONNECTED
```

| area | files | lines | state |
| --- | --- | --- | --- |
| Safety, calendar, costs | `india_quant/{safety,calendar,costs,config}.py` | 265 | Implemented and tested |
| Data | `india_quant/data/` | 959 | Implemented and tested |
| Strategies | `india_quant/strategy/` | 2,114 | Implemented and tested |
| Futures, options | `india_quant/futures/`, `options/` | 758 | Implemented and tested; historical lots assumed |
| Research | `india_quant/research/` | 1,467 (including this task's additions) | Implemented and tested; **not validated against a known truth until this task** |
| Paper, risk | `india_quant/paper/`, `risk/` | 1,443 | Implemented and tested; disconnected |
| Skills | `trader-*/` | 10,508 | Implemented; tested for what `tests/` covers; run on their own risk checks |
| Dashboard, research assistant | none | 0 | Not started |

**Dependencies.** The core uses the standard library. Research adds `pyarrow` and `numpy`. `numpy` was used
without being declared in `pyproject.toml`: fixed in this task. `hypothesis` is not installed, so the
randomized tests use seeded `random`.

**Mocks.** No production module is mocked. `NotImplementedError` appears only in abstract hooks
(`strategy/base.py:122`, `strategy/options_library.py:199`).

## The 20 known findings

| # | finding | evidence | status |
| --- | --- | --- | --- |
| 1 | Tester has never passed a known winner | No such test existed | **Tested in this task:** see `BACKTEST_VALIDATION.md` |
| 2 | Benchmark comparison incomplete | `research/runner.py` has none. The legacy `trader-backtest` `judge` has an in-sample baseline only | Open |
| 3 | No complete bid/ask evidence | `config/paper/execution.json` is assumptions; no bid/ask history in `../qdata` | Open, needs data |
| 4 | F&O lots assumed in part | `futures/sim.py` `lot_of`, `options/sim.py` `lot_of`: ₹5 lakh before 2024-07-05 | Open |
| 5 | Crash coverage insufficient | Development starts 2020-07-01 in `config/research/protocol.json` | Open |
| 6 | 2021-03-30 F&O missing | `raw/nse/fo/2021-03-30.csv.zip.meta.json` says `not_published`; NSE answers 404 in both formats | Documented |
| 7 | Some taxes and costs unmodelled | No income tax or capital gains tax anywhere in `india_quant/` | Open |
| 8 | Margin and ban list incomplete | `config/paper/execution.json` has flat percentages; no ban-list code | Open |
| 9 | Contract validation incomplete | `paper/models.py` `Instrument.validate` checks form and expiry, not a current master | Open |
| 10 | Exercise STT unverified | `config/costs/zerodha_nse.json` line 12 says it is not modelled | Open |
| 11 | 12-1 momentum tracking claim unsupported | **Confirmed false.** Claimed in `docs/STRATEGIES.md:30`, `research/RESULTS.md:50`, `trader-backtest/SKILL.md:174`; no code does it | Open |
| 12 | Holdout access controlled | `research/runner.py` `holdout`; `tests/test_research.py` holdout guards; 0 runs recorded | Holds |
| 13 | Protective-leg fix holds | `paper/broker.py` `_strands_a_short`; `tests/test_paper.py` naked-short test passes | Holds |
| 14 | Expiry condor lot uncertainty explicit | `research/GAP_RESEARCH_RESULTS.md` | Holds |
| 15 | Intraday history insufficient | About 60 sessions from Yahoo; `not_testable` records in the registry | Open, needs data |
| 16 | Paper broker not on the strategy pipeline | **Confirmed.** No code turns a `strategy.base.Signal` into an `OrderRequest` | Open |
| 17 | Verified market data not connected | **Confirmed.** `paper/` has no network code, by design and by test; nothing calls `on_quote` in production | Open |
| 18 | Skills and risk separate | **Confirmed.** No `trader-*` file imports `india_quant.paper` or `india_quant.risk`; `trader-risk/check.py` is its own engine | Open |
| 19 | Dashboard, assistant incomplete | No code exists | Open |
| 20 | Live trading disabled | Three constants above; `tests/test_paper.py` Safety class | Holds |

## New findings from this audit

- **Inconsistent trade minimums (open, Phase 2).** Development needs 200 trades for per-stock strategies but
  100 for cross-sectional, futures and options. The holdout needs 30, 20 or 15. The directive suggests 200
  and 50, and a profit factor of 1.20 rather than 1.10.
- **Four earlier rejects never saw validation (open).** momentum_12_1, high52_trend, oversold and oversold_bounce
  pass development on current data. Their rejection comes from the older go-live test.
- **The overfitting check is unstable (open).** Six extra sessions moved PBO by up to 0.27
  (`research/DATA_REVISION_RESULTS.md`).
- **Touch fills on stops (open, Phase 1).** `strategy/sim.py` fills a stop exactly at its level, whenever the
  low reaches it, plus 3 bps. This task's market test measured what that is worth on a stepped price.
- **`numpy` undeclared (fixed in this task).**
- **Gates mixed with side effects (fixed in this task).** `development` and `validation` judged, recorded and moved
  status in one body, so nothing could test the gate without changing real records. Judging is now
  `judge_development` and `judge_validation`.

## Next implementation task

Synthetic tester validation, items 1 to 3 of Phase 1: planted edge, noise, deliberate loser, reproducibility.
Pre-registered in `research/tester_validation/PREREGISTRATION.md`.
