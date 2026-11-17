# INDIA QUANT: final acceptance report (16 November 2026, 17:15 IST)

Paper only. Nothing is committed to Git. Every verdict below is one of:
**PASS** (directly tested, evidence named), **FAIL**, **BLOCKED** (needs approval or an unavailable dependency),
**NOT TESTED**.

## 1. System inspection

| Item | Finding | Verdict |
|---|---|---|
| Processes | Daily engine pid 24264 (heartbeat fresh), gap_and_go history download pid 23432, dashboard server. The live feed, main book, shadow book and news service stopped at 15:40 as scheduled. | PASS |
| "PID 33000" | Dead since the 06:14 Windows Update restart. The running daily engine is pid 24264, restarted at 11:23 with approval. Not touched in this work. | PASS |
| Scheduled task | "INDIA QUANT daily forward run", next run 21:30, unchanged. | PASS |
| Reported figures | 345,278 ticks, 747 five-minute candles, 7,180 shadow evaluations: confirmed from telemetry and the recorder status. | PASS |
| Strategy registry | 50 entries = 47 versions of 38 strategies + 3 intraday runtime candidates; all load. | PASS |
| Session supervisor | Not running (no session now). Proven in simulation and tests only. | NOT TESTED live |
| Stale or inconsistent runtime | The daily engine still runs its 11:23 code: it will not load 8 newer strategy versions until restarted. | BLOCKED (approval) |
| History download | 111 of 291 symbols stored; about 8 more hours. | In progress |
| Working tree | 3 modified files, plus the new `india_quant/ops/` package, 2 test files, 4 docs. Uncommitted. | BLOCKED (approval) |

## 2. Dashboard redesign

The old page was one screen of large cards with a decorative 3-D orb. It is replaced by a terminal:

- **Shell:** a status bar (IST clock, session, engine readiness, Kotak, last tick, news, kill switch, PAPER ONLY, date) and a
  10-page navigation.
- **Design system:** graphite/navy surfaces; one blue accent; emerald, red and amber used only for state and sign;
  monospaced tabular numbers; one table component (search, sort, pagination, row detail), one drawer, one modal.
- **Charts, all from real records:** candlesticks from the engine's candle store (gaps left empty, flagged candles
  shaded); cumulative closed-trade P&L; a strategy × date P&L heatmap; a session timeline with recorded candles and
  feed outages.
- **Removed:** the 3-D orb, the tilt effect and the large gradient cards.
- **Not used:** Figma. The design was built directly in code so that every element is wired to real data.

Screenshots: `docs/acceptance_2026-11-16/` (`before_overview.jpg`; `after_overview_1440.jpg`, `after_markets_1440.jpg`,
`after_history_1440.jpg`, `after_overview_mobile_375.jpg`).

## 3. Dashboard acceptance matrix

Evidence key: **ST** = in-browser self-test (`await IQ.selftest()`, 44 checks, run twice against the live backend,
44/44 both times); **TT** = `tests/test_terminal.py` (34 tests); **TO** = `tests/test_ops.py` (19 tests);
**BR** = checked by hand in the browser.

| Page / feature | Rendering | Data source and values | Empty state | Filter / sort / page | Verdict |
|---|---|---|---|---|---|
| 1 Overview | ST | Orders and fills equal the book (ST); totals equal the sum of rows (ST) | "No market record" (BR) | n/a | PASS |
| 2 Live Markets | ST, BR | Candle counts and OHLC equal the candle store (TT); change is against NSE's previous close, None when absent (TT) | Tested on an empty day (TT) | Instrument search, timeframe switch (BR) | PASS |
| 3 Strategy Centre | ST | 50 rows = registry (ST, TO); detail for all 50 keys (TT) | n/a | Market, timeframe, version filters; search; sort both ways; pagination (ST) | PASS |
| Strategy detail | ST | Research row matches id and version for all 47 (TT) | "No historical result" for runtime candidates | Tables in the drawer | PASS |
| 4 Paper Trading | ST | Orders, fills, exits, closed positions and lifecycle equal the ledger; slippage and P&L recomputed (TT) | "No paper order" (BR, TT) | Three books kept apart (ST, TT) | PASS |
| 5 Portfolio and Risk | ST | P&L equals telemetry; risk decisions equal the ledger (TT) | "No open position" (BR) | Decision search | PASS; sector concentration NOT AVAILABLE (no sector data on positions; the page says so) |
| 6 News Intelligence | ST | Events and source health from the news store; decisions from the ledger's news layer | "The news layer made no order decision" (BR) | Search; event detail (ST) | PASS |
| 7 Research | ST, BR | 47 rows from the results file; verdicts never upgraded (TT) | n/a | Search, sort, row detail | PASS |
| 8 Session History | ST, BR | 11 sessions; series and heatmap from the shadow ledger | Empty series on an empty home (TT) | Click a session to open it (BR) | PASS |
| 9 System Health | ST | 15 services from measured checks; alerts; supervisor log | "No supervisor event yet" (BR) | Service detail (ST) | PASS |
| 10 Settings and Controls | ST | Limits and folders from configuration (TT) | n/a | n/a | PASS |
| Date filter | BR | 13 Nov shows 35 of 50 evaluated, 275 signals, −₹21,308, matching the audit | History banner shown | n/a | PASS |
| Browser reload | BR | Page and filters persist; the date returns to today | n/a | n/a | PASS |
| Backend unavailable | BR | Banner "DASHBOARD BACKEND NOT ANSWERING", last data kept, recovers by itself | n/a | n/a | PASS |
| Loading state | BR | Skeleton rows until the first reply | n/a | n/a | PASS |
| Layout 1920, 1440, 1366, 768, 375 px | Scripted audit of all 10 pages at each size: no page overflow, no element outside the viewport | n/a | n/a | n/a | PASS; one mobile top-bar overlap found and fixed, not re-screenshotted |
| Keyboard | Escape closes drawer and modal; sortable headers and rows focusable (ST partly) | n/a | n/a | n/a | PASS for Escape; full keyboard walk NOT TESTED |
| Colour contrast | Not measured with a tool | n/a | n/a | n/a | NOT TESTED |
| Live refresh during market hours | Needs a live session | n/a | n/a | n/a | NOT TESTED |

## 4. Test results

| Suite | Result |
|---|---|
| `tests/test_terminal.py` (new) | 34 passed |
| `tests/test_ops.py` | 19 passed |
| In-browser self-test | 44 of 44, twice |
| Full suite (all 1,070 tests, run after the redesign) | 1,070 passed in 30 min |
| `python -m india_quant.ops simulate` | 11 of 11 criteria |

## 5. START SESSION (isolated: temporary folders, a recording spawn; nothing was started)

| Check | Verdict | Evidence |
|---|---|---|
| Invokes the supervisor (`-m india_quant.ops session`) | PASS | `StartSession.test_it_invokes_the_supervisor…` |
| Prevents a duplicate session | PASS | A live supervisor lock refuses; the supervisor itself exits with code 3 |
| A stale lock of a dead process does not block | PASS | test |
| Checks the day and time (no session, after 15:40) | PASS | test, with the reason in the reply |
| Asks for the Kotak login in its own window | PASS for the message; the real window is NOT TESTED (needs a live start) |
| Does not claim readiness | PASS | Reply has `ready: false`; the state stays WAITING_FOR_LOGIN |
| Names failed dependencies | PASS | Feed, both books and the failing news source with its error |
| The real button on the real system | NOT TESTED | By instruction: no production session was started to test it |

## 6. KILL SWITCH (isolated: a fixture session in temporary folders; production was not touched)

| Check | Verdict | Evidence |
|---|---|---|
| Prevents new entries | PASS | No BUY fill after the kill; a later entry is REJECTED with the kill switch as its reason |
| Preserves protective exits | PASS | The open position is still exited; no position left; none unprotected; reconciliation clean |
| No duplicate cancellations | PASS | Every cancelled order id appears once |
| Reason and time recorded | PASS | On the ledger, in the control inbox result and in the ops log |
| Applies to all three books | PASS | One queued command per book; the dashboard writes no ledger itself |
| Stays engaged after a restart | PASS | A new runtime on the same folder starts engaged |
| Release uses the engine's own rules | PASS | Released by `engine.resume`; both events on the ledger |
| Confirmation and a reason are required in the UI | PASS | ST |
| The real switch on the real system | NOT TESTED | By instruction |
| On the daily engine | PASS for queuing only; its application by the running daily engine is NOT TESTED |

## 7. Strategy registry completeness: PASS

All 50 entries have exactly one venue and an audit record per session (`RegistryCompleteness`, 7 tests):
- 25 daily stock versions → the daily shadow book;
- 18 futures and options versions → the nightly forward tracker on F&O data;
- 7 intraday → the intraday shadow book.

Open item: the audit record is per strategy per session. A per-instrument evaluation record exists for the daily book
(signals, rejections by class) but not for each intraday candle.

## 8. Live data integration: PASS for 16 November, degraded

Real ticks reached the candle engine and the strategies. But there was no 09:15 candle (late start), 12 feed outages
and 62 of 75 five-minute candles per stock, so no intraday rule could signal.

## 9. News integration: PASS on fixtures and live ingestion; the live decision path is NOT TESTED

- 10-criterion news demonstration passes: timestamps, duplicates, entity mapping, the gate, fail-closed, exits never
  gated.
- 660 real announcements were ingested today with their publication times.
- No order reached the news layer today, so no real news decision exists yet.
- Historical news (GDELT) stays in research and is never shown as live.
- Wider licensed coverage was not priced in this pass.

## 10. Session supervisor: PASS in simulation; NOT TESTED live

It reaches READY only on measured health; detects stale telemetry, ticks and candles, missed evaluations and a dead
service; restarts a dead service; closes and reports.

## 11. Paper lifecycle: PASS on synthetic data; NOT TESTED live

Signal → order → risk gate → fill → protective stop → exit → reconciliation. No real paper trade can occur until a
strategy is approved.

## 12. Security

| Check | Verdict |
|---|---|
| Binds 127.0.0.1 only; refuses a foreign Host header (DNS rebinding) | PASS |
| Controls need the page token and a local Origin; GET never triggers one | PASS |
| No credential word and no token in any API reply; the control token appears once, only in the page | PASS |
| A hostile reason string is stored as text, never executed; length capped | PASS |
| Path traversal in `symbol`, `key` and the URL path | PASS (compared as text or 404) |
| No order endpoint; no import of the order adapter or the login session | PASS |
| No external script, style or font; all dynamic text escaped | PASS |
| Login to the dashboard itself | Not present by design (local machine only). Anyone with access to this Windows account can use it. |

## 13. Performance

- `/api/state`: about 1.1 s with the test suite running at the same time; other endpoints 0.02–1.5 s.
- Results are cached for 3 s and refreshes never overlap.
- Strategy detail takes about 2 s (it reads the whole shadow ledger). Acceptable; could be indexed later.

## 14. Outstanding blockers

1. **Kotak login before 09:15** (manual by design).
2. **Daily engine restart** to load every strategy version: needs approval.
3. **Git commit**: needs approval.
4. **Unstable internet** (12 feed drops today).
5. **gap_and_go data**: about 8 more hours; its one-time test has not run (registry: 0 confirmatory records, chain intact).
6. **No approved strategy**: the main paper book will stay empty; shadow books carry the observation.
7. **Not tested**: the real START and KILL buttons, a live supervised session, colour contrast, a full keyboard walk.

## 15. Next-session launch procedure (Tuesday 17 November 2026)

1. 08:30: PC on mains power, lid open, internet checked.
2. 08:45: `powershell -ExecutionPolicy Bypass -File scripts\start_trading_day.ps1` (opens the terminal and the
   supervisor).
3. Before 09:15: type the Kotak login in the window that asks for it.
4. Check the terminal: Engine cell READY (green); System Health all healthy; Strategy Centre shows 7 of 7 intraday
   loaded; Live Markets shows the first candle at 09:15.
5. 09:15–15:30: no code changes. Watch Overview alerts and System Health.
6. After 15:40: the supervisor writes `ops/reports/session-2026-11-17.md`. After the 21:30 data run:
   `python -m india_quant.ops report --date 2026-11-17` fills in the daily and F&O strategies.
7. If the session starts late, the report and the terminal say so; it is not a full session.
