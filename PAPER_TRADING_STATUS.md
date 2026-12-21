# Paper trading status

## Current release check (19 December 2026)

The latest strategy registry has three `PAPER_ACTIVE` momentum research
candidates and 39 rejected families. `PAPER_ACTIVE` permits evidence capture
in the paper/shadow execution path. It does not establish a profitable
strategy or live readiness. All three candidates failed the current release
assessment. No qualifying prospective sessions or entry-fill sessions are
recorded for them. Both validated and adjusted cash data end on 17 December
and the 18 December session is required. The next monthly session requires
an independently verified calendar. The Kotak route remains dry-run only.

See `research/reports/readiness_recheck_2026-12-19.json` for exact checks and
`research/VARIANCE_MANAGED_RESULTS_2026-12-19.md` for the latest exploratory
ETF allocation research. No live order route was enabled.

The following section is the original historical snapshot from November.

As of 2026-11-10. **Live trading is disabled** (`india_quant.safety.LIVE_TRADING_ENABLED = False`), and nothing in this
repository can reach a broker.

| piece | state | evidence |
| --- | --- | --- |
| Paper broker: orders, partial fills, stops, costs, hash-chained ledger, restart by replay | built (Phase 6) | `docs/PAPER_BROKER.md`, `research/paper_e2e_phase6.py` |
| Bridge: approved strategies to the broker, one EOD session at a time | built | `india_quant/live/bridge.py`; reproduces the backtest engine's exit dates on 32 of 32 synthetic round trips (`tests/test_live.py`) |
| Daily run: fetch NSE data, forward tracker, paper sessions, report | built | `python -m india_quant.live daily --root ../qdata`; report in `<data>/live/reports/latest.md` |
| Paper engine: events -> strategies -> signals -> two risk layers -> orders (state machine) -> paper fills -> positions, P&L, one ledger; background process, lock, control, recovery | built (phase 1, 2026-11-13) | `docs/PAPER_ENGINE.md`; `python -m india_quant.engine demo`; `tests/test_engine.py` |
| Dashboard | built | `streamlit run dashboard/app.py -- --root ../qdata` (127.0.0.1 only) |
| Scheduled daily run | **not set up** | run it once each evening after about 19:00 IST, by hand or with Task Scheduler / cron |
| Strategies trading on paper | **none** | no strategy is PAPER_APPROVED: none passed its gates |

**How fills work on paper:** each session is replayed from the day's bar as quotes:
- at the open, orders go in and the open is quoted again, so market orders fill at the open;
- at the low, the stop is tested;
- at the high, the stop is swapped for the target, which fills only if the price trades through it;
- at the close, timed exits are sold.

That is the backtest's conservative order. It is not a substitute for live quotes. A forward paper result is therefore close to a
forward backtest, and that is how it should be read.

**Liquidity:** the bridge sizes entries with the backtest's own liquidity cap (`india_quant.liquidity.stock_entry_cap`). The risk
engine's 5 % and the matching engine's 10 % are real-time, intraday checks on top of it, recorded in `config/execution/liquidity.json`.

**Known limit:** the risk engine allows 5 open positions. A monthly 10-stock strategy, if approved, would have half its picks refused.
Either the limit or the strategy's size would need a decision before approval.
