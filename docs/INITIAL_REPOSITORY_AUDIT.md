# Initial repository audit (Phase 0)

Audited 2026-11-01 at commit `6c64e28` (branch `main`, in sync with
`origin/main`). Every number below was measured in this audit, not copied
from an earlier report.

## 1. Baseline

| item | measured |
| --- | --- |
| Automated tests | **90 run, 90 pass** (`python -m unittest discover -s tests`, 6.2 s, Python 3.13.7 on Windows). The directive mentions 81: that was before the last commit, which added 9 strategy tests. |
| Tool code | 13 Python tools, 9,840 lines (`trader-*/*.py`) |
| Test code | 8 test modules, 1,195 lines, 22 fixture files captured from live sources on 2026-11-01 |
| Third-party dependencies | none: every tool is standard-library Python 3.8+ |
| Tracked files | 66 + research notes; no binaries except gzipped fixtures |

## 2. Existing architecture

A pack of 13 Claude skills. Each skill is a folder with a `SKILL.md` (the
instructions Claude follows) and one standalone Python CLI. Skills talk to
each other only through JSON files in a `trader/` working folder:

```
trader-scanner  -> trader/universe.txt, trader/watchlist.json
trader-news     -> trader/newsgate.json (--gate), trader/state/news.json
trader-entry    -> trader/entry.json
trader-exit     -> trader/plan.json
trader-timemachine -> trader/timemachine.json
trader-budget   -> trader/orders.json            (reads plan, config, prices, portfolio)
trader-risk     -> trader/state/risk.json        (reads orders, config, newsgate, validation, broker log)
trader-broker   -> trader/state/broker.json, trader/portfolio.json (dry-run tickets for Zerodha Kite MCP)
trader-alerts   -> trader/alerts.json, trader/prices.json
trader-analyst  -> trader/metrics.json           (Screener.in quarterly results)
trader-flows    -> stdout / JSON                 (bulk/block deals, FPI flows, participant OI, SAST)
trader-backtest -> trader/backtest*.json, trader/validation.json
trader-goal     -> stdout / JSON                 (reads trader/backtest.json)
```

Dependency map (who reads whose output):

```
scanner -> news -> entry -> exit -> timemachine -> budget -> risk -> broker
                    \-> news --gate --------------------------^      |
backtest --validate -------------------------------------------^      v
backtest -> goal                                      alerts <- exit, broker
scanner (find_setups) <- backtest daily (imported by path)
```

## 3. Implemented functionality

| area | state |
| --- | --- |
| NSE calendar | 2026 holidays from NSE circular 212/2025 + CMTR 07/2026; IST; 9:15-15:30 session; no 2027 |
| Universe | NSE `EQUITY_L.csv`, EQ series only |
| Market data | Yahoo chart/spark (unofficial) for bars and quotes |
| Scanner | 5 daily-close setups; intraday 15-minute opening-range breakout |
| News | Google News (India) + NSE announcements RSS; trusted-source gate with BLOCK / CAUTION / CLEAR, NSE board meetings and bulk/block deals |
| Entry / exit | bar-close triggers; stops and targets on NSE's tick grid; flat by 15:15 |
| Simulation | Time Machine: 10,000 bootstrap replays of the rest of a session |
| Sizing and risk | whole shares, max loss, position cap, daily loss and trade limits, entry window, news gate, go-live gate (validation + 20 dry-run days) |
| Broker | Kite MCP tickets only; dry run by default; explicit-yes parsing; SL-M stop after fill |
| Backtests | intraday ORB (60 sessions, 5-minute bars), daily setups (5 years), 3 pre-registered swing strategies, `validate` gate |
| Research hygiene | pre-registration committed before testing; results recorded including failures |

## 4. Missing functionality (against the directive)

| directive area | status |
| --- | --- |
| Shared core (config, instrument master, calendar, sessions, event bus, logging) | **missing**: each tool carries its own copy |
| Effective-dated, segment-specific cost engine | **missing**: two hard-coded copies, cash only, already out of date (see §6) |
| Futures and options | **missing** entirely: no instrument master, no lot sizes, no expiries, no contract selection |
| Data layer (raw / validated / processed, versions, quality checks) | **missing**: data is fetched on demand; a day cache only |
| Corporate-action handling | **missing**: Yahoo's split-adjusted closes are used as-is |
| Point-in-time index constituents | **missing**: today's Nifty 50 / Next 50 lists are used for the past |
| Walk-forward, holdout, parameter sensitivity, block bootstrap, PBO | **missing**: only a single resample of trade R and a two-universe check |
| Strategy interface and lifecycle (RESEARCH ... REJECTED) | **missing**: strategies are functions inside `backtest.py` |
| Experiment registry (every run recorded) | **partial**: research notes in Markdown, no machine-readable registry |
| Paper broker (fills, partial fills, cancels, margin, ledger) | **missing**: tickets only; no simulated execution or P&L |
| Portfolio risk (sector, correlation, Greeks, weekly loss, kill switch) | **missing** |
| Dashboard, database, migrations, Docker | **missing** |
| ML research | **missing** (correctly, until baselines exist) |

## 5. Technical debt

1. **Duplication** (measured): the NSE holiday table is copied in 7 tools,
   the IST helpers in 11, the cost model in 2, the tick-size table in 2,
   Yahoo fetching in 6. A rule change must be made in up to 11 places.
2. `backtest.py` (1,165 lines) mixes data loading, four engines, the
   validator and a CLI.
3. `backtest.py daily` imports `trader-scanner/scan.py` by path: a hidden
   coupling between skills.
4. Configuration is spread across `trader/config.json`, CLI defaults and
   module constants.
5. No structured logging; tools print prose.
6. Six broad `except Exception` blocks: all reviewed, all only guard reading
   an HTTP error body. Harmless, but should be narrowed.

## 6. Research weaknesses (the most important section)

1. **Costs are out of date.** NSE revised transaction charges from
   2026-03-01 (circular NSE/FA/73061): cash ₹306.99 + ₹0.01 IPFT per crore
   each side. The tools use ₹297. STT on F&O rose from 2026-04-01 (Finance
   Act 2026, per secondary sources). Small for cash, but it shows why costs
   must be effective-dated data, not constants.
2. **Survivorship bias.** Every multi-year backtest uses today's Nifty 50
   and Next 50 lists. Stocks that left the indices are missing. This
   flatters every long strategy, and momentum most of all.
3. **No true holdout.** All five years were used while exploring (the
   oversold investigation looked at the Nifty 50, then the Next 50, then
   several holding periods). The pre-registered three were run once, but on
   data that had already been looked at for other rules.
4. **Multiple testing.** About 20 variants were examined across sessions.
   No correction (e.g. deflated Sharpe, PBO) was applied. The go-live gate
   partly compensates by requiring two universes and the last 12 months.
5. **Data quality.** Yahoo is unofficial: no completeness reports, no
   validation of OHLC consistency, split adjustment of unknown reliability,
   dividends not adjusted.
6. **Intraday sample.** 60 sessions of 5-minute bars; one market phase.
7. **Fill model.** Stop/target collisions are resolved conservatively
   (stop first), gaps fill at the open: good. But there is no spread model,
   no volume participation limit, and next-open fills ignore the pre-open
   auction's price discovery.
8. **Daily-bar ambiguity.** Exits decided at a close are filled at the next
   open (correct), but intraday stops on daily bars cannot know the path.

## 7. Security and safety review

| check | result |
| --- | --- |
| Credentials in code or config | none found (`grep` for key/secret/password/token: only the yes-parser's word tokens) |
| Broker login | via Zerodha's own page through the MCP `login` tool; never in chat |
| Live trading | possible today if the user sets `"paper": false` **and** a strategy passes `validate` **and** 20 dry-run days exist. The directive requires live trading to be disabled outright: **must add a hard `LIVE_TRADING_ENABLED = false` lock** |
| Code execution risks | no `eval`, `exec`, `pickle`, `subprocess`; one `importlib` load of a sibling skill by fixed path |
| Network | HTTPS only, polite pauses, no cookie tricks; NSE bot-checked APIs deliberately not used |
| Input files | JSON parsed with `json`; CSV with `csv`; XML with `xml.etree` from trusted public feeds (no external entities resolved by default in CPython) |

## 8. Reusable as-is

- Tick-size logic, IST conversion, NSE holiday data, Zerodha cost formula
  (logic sound; values to move into dated config).
- Risk check's order fingerprinting, entry/exit distinction, daily limits,
  news gate and go-live gate.
- Broker ticket explicit-yes parser and dry-run flow.
- Backtest trade simulator (`run_trade`, `signal`, `daily_trade`), the
  `judge` validator and the pre-registration discipline.
- News gate (trusted sources, red flags, board meetings, deals).
- All fixtures and tests.

## 9. Migration plan (incremental, nothing working is deleted)

1. Add a shared core package `india_quant/` (config, calendar, costs,
   instruments, safety, logging) with its own tests. Skills keep working
   unchanged.
2. Point skills at the core where it exists, with their embedded copy as a
   fallback, one skill per change, tests green after each.
3. Move strategies behind a common interface with versioned definitions;
   keep `backtest.py` CLI commands as thin wrappers.
4. Add the data layer (raw / validated / processed, NSE bhavcopies first),
   then rebuild research on official end-of-day data.
5. Paper broker, portfolio risk, dashboard, in that order.

The full phase plan is in `docs/ARCHITECTURE_AND_ROADMAP.md`.
