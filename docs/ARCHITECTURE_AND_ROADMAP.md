# INDIA QUANT: architecture proposal and roadmap

Written 2026-11-01 after the Phase 0 audit (`INITIAL_REPOSITORY_AUDIT.md`) and
the market research (`INDIAN_MARKET_MICROSTRUCTURE.md`).

## 1. Principles

- **Evidence over features.** A component is "done" when it is tested and
  documented, not when its file exists.
- **Paper only.** `LIVE_TRADING_ENABLED = False` is a code constant. No phase
  changes it. Live execution is out of scope.
- **Keep what works.** The 13 skills stay usable throughout; new code arrives
  beside them and replaces their internals one at a time, tests green after
  each step.
- **Configuration is data.** Holidays, costs, lot sizes, tick sizes and
  expiries are dated records in `config/` or downloaded NSE files.
- **Robustness over backtest profit.** The research engine is built to reject
  strategies; the system may conclude that nothing qualifies.

## 2. Architecture

```
india-day-trader-skill/
  india_quant/                  shared core (new), Python 3.10+, stdlib-first
    safety.py                   LIVE_TRADING_ENABLED = False and the checks around it
    config.py                   one loader for config/*.json, with validation
    calendar.py                 NSE sessions and holidays from config, IST/UTC handling
    costs.py                    effective-dated, segment-specific cost engine
    instruments.py              (Phase 1b) instrument master: EQUITY_L, fo_mktlots, bhavcopy contracts
    data/                       (Phase 1b) providers, raw/validated/processed store, quality checks
    strategy/                   (Phase 2) interface, registry, versioned definitions
    research/                   (Phase 3) backtester, validation, walk-forward, Monte Carlo, registry
    paper/                      (Phase 6) simulated broker, ledger
    risk/                       (Phase 6) portfolio risk engine
  config/                       dated market rules and user settings (JSON)
  trader-*/                     the 13 Claude skills (unchanged interface)
  dashboard/                    (Phase 7) Streamlit app
  docs/  research/  tests/
```

### Decisions (and why)

| topic | decision | reason |
| --- | --- | --- |
| Language level | core requires Python 3.10+; skills stay 3.8+ until migrated | typed code (`dataclass`, `X | None`); this machine runs 3.13 |
| Dependencies | core is standard library; research extras (pandas, pyarrow, duckdb, scipy) optional | skills must keep running anywhere; heavy libraries only where they earn it |
| Research storage | Parquet files (pyarrow, installed) queried with DuckDB (to install in Phase 1b) | columnar, versionable, no server |
| Application storage | SQLite (stdlib) for the ledger, experiment registry and audit records, with numbered SQL migrations; PostgreSQL later only if multi-user | single-user, local, no server to secure; the directive asks to avoid unnecessary infrastructure. Schema written to be portable |
| Config format | JSON | stdlib on 3.8+; no YAML dependency in the skills |
| Logging | `logging` with a JSON formatter | structured, no dependency |
| Dashboard | Streamlit (installed) + Plotly (to install in Phase 7) | per the directive |
| Docker | a single image for research + dashboard, Phase 7 | Docker is available on this machine |

## 3. Data-source assessment

| need | source | grade | status |
| --- | --- | --- | --- |
| EOD cash prices | NSE CM bhavcopy (official, unadjusted) | authoritative | testable; needs corporate-action adjustment |
| EOD futures and options, OI, lot sizes, expiries | NSE F&O bhavcopy (UDiFF from 2024-07-08, legacy before) | authoritative | **testable**: EOD options research possible on real contracts |
| Intraday cash bars | Yahoo (60 days of 5-min) | unofficial, prototyping | limited; paid vendor needed for depth |
| Intraday futures / options | none free | n/a | **NOT TESTABLE** without a paid vendor (TrueData, Global Datafeeds) or Kite Connect (no expired options) |
| Bid/ask history | none free | n/a | spreads modelled and stress-tested, never assumed zero |
| Point-in-time constituents | not found free | n/a | survivorship bias remains and is disclosed in every report |
| Corporate actions | NSE site (bot-checked API) | n/a | Phase 1b: compare CM bhavcopy vs adjusted series to detect splits/bonuses; flag, do not guess |
| News / filings | NSE RSS, Google News | good for live gate | already implemented; not backtestable |

## 4. Critical risks

1. **No edge exists in the strategies tested so far.** The roadmap must not
   be read as a path that ends in profit; it ends in evidence.
2. Survivorship bias with no free point-in-time constituent data.
3. Options research without bid/ask: EOD settlement prices overstate fill
   quality; results are capped at "EOD research" grade.
4. Free sources (Yahoo, Google News, Screener) can change or vanish.
5. Regulatory: any future live automation falls under SEBI's retail algo
   framework (broker-registered strategies, algo IDs, static IP).
6. Scope: the full directive is many weeks of work; each phase is delivered
   with evidence, not all at once.

## 5. Phased roadmap

| phase | content | exit criteria |
| --- | --- | --- |
| 0 | audit, market research, this plan | docs reviewed; baseline tests pass (done 2026-11-01) |
| 1a | core: safety lock, config, calendar, dated cost engine; live lock wired into the skills | unit tests; skills unchanged in behaviour except the lock |
| 1b | instrument master (cash + F&O from NSE files), data store (raw/validated/processed), bhavcopy ingestion with quality reports | completeness report for 5 years of NSE EOD data (see `docs/DATA.md`). **Done 2026-11-02**: 1,305 weekdays, 0 anomalies |
| 1c | move the skills onto the core (calendar, costs, data) with their embedded copies as fallback; re-run every published backtest on the new costs | identical results except the documented cost change. **Done 2026-11-02**: met; NSE data confirms every conclusion (`research/RERUN_PHASE1C.md`) |
| 2 | strategy interface + registry; port existing strategies; cash strategies from the directive list | each strategy has a versioned definition and unit tests. **Done 2026-11-02**: 17 strategies, parity OK (`docs/STRATEGIES.md`) |
| 3 | research engine: holdout split frozen first, walk-forward, sensitivity, block bootstrap, stressed costs, PBO, experiment registry, lifecycle statuses | every run recorded; leaderboard from the registry. **Done 2026-11-03**: protocol frozen first, 20 runs recorded (hash-chained), no strategy passed validation, holdout unused (`research/PHASE3_RESULTS.md`) |
| 4 | futures research on EOD bhavcopies (index futures first) | as phase 3. **Done 2026-11-05**: rules committed first, NIFTY and BANKNIFTY only (on liquidity), all 4 strategies rejected, holdout unused (`research/PHASE4_RESULTS.md`). Stock futures not studied |
| 5 | options: contract selection on real bhavcopy contracts, EOD research; intraday marked NOT TESTABLE | as phase 3. **Done 2026-11-05**: rules committed first, all 4 strategies rejected, holdout unused, intraday NOT TESTABLE (`research/PHASE5_RESULTS.md`) |
| 6 | paper broker (orders, partial fills, rejections, margin, ledger) + portfolio risk engine + kill switch | failure tests (stale data, duplicates, rejects) pass. **Done 2026-11-05**: the directive's failure list passes; no strategy is approved to use it yet (`docs/PAPER_BROKER.md`) |
| 7 | Streamlit dashboard, Docker | every chart labelled backtest / out-of-sample / paper |
| 8 | Claude research-assistant skills over the structured outputs | skills read registry outputs only |
| 9 | extended paper trading of anything that reached PAPER_APPROVED | monthly health reports |

## 5b. Open items against the directive (recorded 2026-11-05)

Marking a phase done means its exit criterion was met, not that everything the
directive lists was covered. Still open:

- **Weekend sessions: fixed 2026-11-05.** The ingest asked for weekdays only and missed
  10 NSE sessions. They are now in the data, every tested strategy was re-run, and no
  verdict changed (`research/DATA_REVISION_RESULTS.md`). NSE has no F&O file for
  2021-03-30, so that one session stays missing.
- **End-of-day gaps: tested 2026-11-05.** Futures basis, futures momentum, directional
  long calls and puts, debit spreads and expiry-day research were pre-registered under
  protocol v7 and run. All nine strategies are REJECTED and no holdout was used
  (`research/GAP_RESEARCH_RESULTS.md`). The expiry-day condor's rejection depends heavily
  on the lot assumed before 2024-07-05; that file says how much.
- **Research not done:**
  - intraday, with no free data: Index Futures ORB, VWAP trend following, intraday
    momentum, and the intraday form of volatility breakout (fut_vol_breakout is only a
    daily proxy), and all intraday option research;
  - stock futures and stock options;
  - ML research (section 10 of the directive), and regime analysis.
- **Historical lot sizes.** Option and futures results before 2024-07-05 use an assumed
  lot worth ₹5 lakh, because NSE's files of that time carry none. It errs towards higher
  costs, and for high-turnover option structures the size of that error matters.
- **Metrics: added 2026-11-05.** Sharpe, Sortino, recovery factor, tail loss, turnover,
  cost-to-gross-profit, exposure, consecutive losses and monthly performance are in
  every run record, and in `research/METRICS.md` for all 30 strategies. They are
  reported, and no gate uses them.
- **Status.** The directive's INSUFFICIENT EVIDENCE label is not used: a strategy
  under the trade minimum is REJECTED, with the reason in its report.
- **Gates differ from the directive's suggested ones.** Its suggestion of profit
  factor above 1.20 and 50 out-of-sample trades was not used: the development gate is
  1.10 and the futures and options holdouts need 15 trades. Stricter gates would not
  change any outcome so far, since nothing has passed.
- **Instrument master.** Eligibility, F&O ban lists and lot sizes are not yet checked
  live against a current exchange master.

## 6. Phase 1a tasks (started 2026-11-01)

1. `india_quant/safety.py`: `LIVE_TRADING_ENABLED = False`; `assert_paper()`.
2. Wire the lock into `trader-broker` and `trader-risk`: with the lock off,
   `"paper": false` is refused outright (stronger than the go-live gate).
3. `config/calendar/nse_2026.json` and `india_quant/calendar.py`.
4. `config/costs/*.json` (dated, sourced) and `india_quant/costs.py` for cash
   intraday, cash delivery, futures and options.
5. Unit tests for all of the above, including dated cost changes.
6. Full test run, docs, commit, push.
