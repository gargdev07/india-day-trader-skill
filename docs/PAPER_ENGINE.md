# The paper-trading engine (phases 1 to 3)

`india_quant.engine` is an independent process. For each market event it goes through every step:

1. evaluates strategies and generates signals;
2. passes each signal through risk approval;
3. creates the order and sends it to paper execution;
4. processes fills and updates positions;
5. records P&L on a persistent ledger.

It needs no AI service and survives the terminal that started it. **Paper only:** `india_quant.safety.LIVE_TRADING_ENABLED` is
`False`, and the engine has no network code and no broker adapter.

## What it is built from

| step | module | reused or new |
| --- | --- | --- |
| market events | `engine/events.py`, `engine/models.py` | new |
| strategies → signals | `engine/strategies.py` | new runtime; research strategies run through their own `prepare` / `signal_at` / `exit_plan` |
| risk, layer 1 | `engine/risk.py` (`config/engine/engine.json` `risk`) | new |
| risk, layer 2 | `india_quant/risk/engine.py` (`config/risk/limits.json`) | existing; the broker runs it on every submit |
| orders | `engine/oms.py` | new state machine over the broker's orders |
| execution | `india_quant/paper/broker.py`, `matching.py` | existing; one addition, `PaperBroker.record` |
| positions, cash, P&L, kill switch | `PaperBroker` / `State` | existing |
| persistence | `india_quant/paper/ledger.py` | existing append-only, hash-chained SQLite ledger |
| engine core, recovery, reconciliation | `engine/engine.py` | new |
| process, lock, control, health | `engine/service.py`, `engine/__main__.py` | new; the lock is the daily run's `RunLock` |
| demonstration | `engine/demo.py` | new |

**One ledger.** Engine and broker write to the same ledger, `<home>/ledger.sqlite`. It holds:
- every market event, signal, risk decision, order and order transition;
- every strategy switch, error, start and stop;
- every broker order, fill, cash change and kill-switch event.

A restart replays that one file, so engine and broker can never be restored to different moments. Fills, positions and cash have one
writer, the broker, and the engine's order states are derived from it. A fill therefore updates a position exactly once.

## The lifecycle of one event

1. **Validate.** The event must be well formed (aware timestamp, positive price, a bar's price inside its range) and new (its
   `event_id` not seen before, even across restarts). It must be in time order for its instrument, not from the future, and not
   stale: older than `risk.max_event_age_seconds` against the engine clock.
   - A refused event is recorded with its reason.
   - A duplicate is counted and ignored.
2. **Mark and fill.** The event becomes a quote to the paper broker, which marks to it and fills working orders according to
   `config/paper/execution.json`:
   - a 500 ms latency;
   - the far side of the book plus slippage;
   - 10 % participation in the volume traded since the previous quote;
   - nothing fills when volume is unknown;
   - costs from `india_quant.costs`;
   - session hours from the NSE calendar.
3. **Sync orders.** The order manager turns fills, cancels, expiries and rejections into state transitions. Working orders older
   than `execution.max_order_age_seconds` are cancelled (`CANCEL_PENDING` → `CANCELLED`); any part already filled stays filled.
4. **Route.** Orders a restart left `CREATED` or `RISK_APPROVED` go out on their instrument's next event.
5. **Strategies.** Each strategy evaluates the event.
   - A signal is recorded, sized and turned into an order, then goes through engine risk, broker risk and acceptance.
   - It fills on a **later** event, never on the one that produced it.
   - A strategy that declines records why (for example "order still working" or "already holding").

**Determinism.** Signal ids (`TEST-…` or `SIG-…`) are a hash of the strategy, instrument, side and triggering event. Order ids are
`ORD-<signal id>`, and the broker refuses an order id twice. Replaying the same events therefore cannot create a second signal,
order or fill.

**Order states:** `CREATED → RISK_APPROVED → SUBMITTED → PARTIALLY_FILLED → FILLED`.
- `CREATED` and `RISK_APPROVED` can go to `REJECTED`.
- `SUBMITTED` and `PARTIALLY_FILLED` can go to `CANCEL_PENDING → CANCELLED`, or to `REJECTED` after acceptance.
- Any order can go to `FAILED` when the ledger cannot be written.
- Every transition is checked against `models.TRANSITIONS` before it is written, so an order cannot skip a state.

## Risk: two layers, both always on

**Layer 1, engine** (`config/engine/engine.json` `risk`):
- kill switch;
- strategy loaded and enabled;
- instrument eligibility: cash only, block list, the strategy's own list, and test strategies on `TEST*` instruments only;
- stale data;
- a duplicate open order for the same strategy, instrument and side;
- maximum order quantity and value;
- position, per-strategy and total exposure as a percent of capital;
- concurrent positions.

**Layer 2, the broker's risk engine** (`config/risk/limits.json`):
- capital and the cash buffer;
- risk per trade (an entry needs a stop);
- open and correlated-group risk;
- daily and weekly loss;
- drawdown;
- gross and sector exposure;
- participation in volume;
- quote age and feed outage;
- losing streaks.

**How the two layers apply:**
- Strategies cannot bypass either layer: only the engine submits orders.
- An order that only reduces a held position passes the exposure limits, because getting out is never blocked. It does not pass
  stale or ineligible data.
- Every decision is an `engine_risk_decision` record with its layer, outcome and reasons.

**The kill switch** is the broker's, kept on the ledger and still engaged after a restart. The broker also engages it
automatically at the daily loss or drawdown limit. `resume` releases it only with a written reason, and only while today's loss
and the drawdown are under their limits.

## Market events and what is not pretended

| source | what it is |
| --- | --- |
| `ControlledSource` | Events given in code or a JSON file: tests and the demonstration. |
| `SpoolSource` | `<home>/inbox/events/*.json`, read by a running engine; `python -m india_quant.engine event …` writes one. |
| `ReplaySource` | NSE end-of-day bars from `processed/cash_eq_adjusted.parquet`, details below. |
| `LiveFeed` | The interface a future broker or vendor feed implements. **None exists**; it raises `NotImplementedError`. |

`ReplaySource` turns each session into an `OPEN` print at 09:15 with volume unknown (so nothing fills on it), then a `CLOSE` at
15:29 with the completed bar and the session's volume.
- **No intraday path is invented.** An order decided at one close fills at the earliest on the next session's close print.
- **Prices are traded prices:** the adjustment factor is removed.
- **Forward period only.** Sessions before `periods.forward_paper_from` (2026-11-02) are refused, so development and holdout
  data are never replayed into paper trading.

**Clocks:**
- `SimClock` follows the event timestamps: replay, tests, and `--clock sim` for controlled events outside market hours.
- `WallClock` is real time: the default for `start` and `run`. With it, a delayed event is stale and refused.

## Strategies

- **`engine_test_threshold`** is the engine's test strategy, and **test only**. It buys a fixed quantity when flat and the price is
  at or above 101, and sells everything when the price is at or below 99. It trades only `TESTCO` and `TESTTHIN`.
  - Its signal and order ids start `TEST-` / `ORD-TEST-`, and its records carry `test: true`.
  - The broker sees its status as `ENGINE_TEST`, which only this engine's broker accepts. `config/risk/limits.json` and the
    strategy registry are unchanged.
  - It is not profitable or approved; it is a fixed rule for exercising the engine.
- **Research strategies** load only with status `PAPER_APPROVED` or `PAPER_ACTIVE`. **None has that status**, so none trades.
  - When one does, a per-stock daily strategy runs on `CLOSE` events through its own `prepare` / `signal_at`. The stop comes
    from `exit_plan`, and the engine sizes the order with `india_quant.limits.position_size` (`sizing_risk_pct` of capital at the stop, capped by the position limit; `config/limits/portfolio.json`).
  - Their entries carry the strategy's own exit plan, and the exit manager applies it and their exit rule (Phase 2 below).

## Running it

```
python -m india_quant.engine init --capital 100000           # once per engine home
python -m india_quant.engine start                           # background process (wall clock, event inbox)
python -m india_quant.engine status | positions | orders | signals | pnl
python -m india_quant.engine kill --reason "..."             # resume --reason "..."; enable/disable STRATEGY --reason "..."
python -m india_quant.engine stop
python -m india_quant.engine run --replay --data-root ../qdata --symbols RELIANCE,TCS --from 2026-11-02 --to 2026-11-12
python -m india_quant.engine verify                          # hash chain + positions/cash/fills reconciliation
python -m india_quant.engine demo                            # the end-to-end demonstration, in its own folders
```

**Where things live:**
- The engine home defaults to `../paper_engine`, beside the repository, or `$INDIA_QUANT_ENGINE_HOME`. Execution data never goes
  into `qdata` or `research/`.
- Logs are in `<home>/logs/engine.log`.
- Health is in `<home>/engine_status.json`, rewritten every 5 s.
- One engine runs per home (`<home>/engine.lock`): a second `start` exits with code 3.

**Control while running:**
- `stop`, `kill`, `resume`, `enable` and `disable` go through `<home>/inbox/control/`. The running engine applies them between
  events and writes each result to `done/`.
- Read-only views open the ledger alongside the engine. They show the last recorded event price as the mark.

**Stopping and crashes:**
- Ctrl+C, SIGTERM or `stop` finish the current event, record `engine_stopped` and release the lock.
- After a crash, the next start takes over the dead process's lock and replays the ledger. `recover()` then:
  - reconciles every order that hadn't finished with the broker;
  - creates a missing order for a signal that has none;
  - lists orders still waiting to be routed;
  - records any reconciliation problem.

## Phase 2: position management, reservations, forward sessions, monitoring

### Exit management (`engine/exits.py`)
**Every open position has a policy.** It is a recorded `engine_exit_policy`, taken from the first of these that exists:
1. the entry signal's `exit_spec`: the test strategy's configured `exits`, or a research strategy's own `exit_plan` at the
   signal (stop distance, target in R, holding period, and its exit rule);
2. the strategy's configured `exits`;
3. `exits.unowned` (5 % stop, 20 sessions), ONLY for a position the engine did not open itself. A strategy must state
   its own exits: one with neither an exit spec on its signals nor configured `exits` is refused at start-up (fix plan
   B4), so no strategy's position falls back to a swing default.

An algo MARKET entry is matched as a LIMIT at the last price plus the broker's protection band (Kotak's published bands,
`config/paper/execution.json` `algo_market_protection`; fix plan B6): a market that ran past it leaves the order
resting. A daily entry is sent after the open, at the opening price (the user's decision of 18 Nov 2026), so on daily
bars a gap is filled at the open, never missed. The modelled cash
half-spread on daily bars follows the stock's median traded value (`cash_half_spread_by_traded_value`, never below the
flat 5 bps; fix plan B7).

**Levels.** They are set on NSE's tick grid from the average fill price:
- the stop, which is the entry's own stop when it had one;
- a target (optional);
- a trailing percentage;
- partial exits at a gain, each selling a fraction;
- a time limit in sessions or seconds.

**On every event of the instrument:**
- The policy follows the broker's position. Exit fills reduce it; when the position is flat, the policy closes and any working
  exit orders are cancelled.
- The high-water mark rises, and a trailing stop moves up, never down. The resting STOP order is modified to the new level.
- Due exits are sent in this priority:
  1. the strategy's own exit (its sell signal, or a research strategy's exit rule on a completed bar);
  2. a stop breached with no resting stop (a gap, or after a restart), sent as a market exit;
  3. time;
  4. target;
  5. partials.
- A full exit cancels the resting stop first, and a partial one shrinks it first. The broker therefore only ever sees exits
  that reduce the position.
- The protective stop is then matched to the remaining quantity and the current level.

**How exits execute:**
- **The stop rests at the paper broker as a STOP order.** It becomes a market order when a print reaches the trigger. A gap
  fills at the worse market price, never at the trigger, and the fill and the gap are recorded in the policy (`gaps`).
- **Other exits are market orders.**
- **Both risk layers still apply.** An exit only reduces risk, so exposure limits and the kill switch never block it; stale data
  and an ineligible instrument do.

**Idempotency and retries:**
- An exit order's id derives from (position, condition, attempt). A condition with an order working, or already filled, is never
  sent again.
- A rejected exit is retried on the next event with the next attempt number.
- After `exits.max_exit_attempts` failures, the position is flagged (`engine_exit_alert`) and the kill switch engaged, while the
  retries continue.
- Protective stops are never cancelled for age.

**Restart:** policies, levels, high-water marks and exit orders replay from the ledger. A resting stop from before the restart
is reconciled, not duplicated. A position whose stop is missing gets one on its next event.

### Unified exposure and risk (`engine/exposure.py`)
Layer 1 now measures one book, and only from replayed ledger state, so it is right after fills, cancellations, rejections and
restarts by construction:
- **Open positions** at their mark, with risk to the managed stop.
- **Every entry order not yet final** (`CREATED`, `RISK_APPROVED`, `SUBMITTED`, `PARTIALLY_FILLED`, `CANCEL_PENDING`): its unfilled
  quantity at the price it was decided at, with risk to its stop. A cancel-pending order stays reserved until the broker
  confirms the cancellation.
- **Pending exits:** listed, never netted against the position.

Limits on that book:
- per strategy: exposure (`max_strategy_exposure_pct`, or the strategy's own) and risk (`max_strategy_risk_pct`, 2 %);
- in total: exposure (80 %) and risk (`max_total_risk_pct`, 3 %);
- position size per instrument;
- concurrent positions, reservations included.

Signals arriving together are checked one after another against the book that already includes the earlier ones'
reservations, so they cannot add up past a limit.

### Forward paper runtime (`engine/sessions.py`)
```
python -m india_quant.engine session --data-root ../qdata                       # every pending forward session, once
python -m india_quant.engine start --forward --data-root ../qdata --poll-seconds 600   # background: picks up new sessions
```
**A session is processed when:**
- it is on or after `forward_paper_from` (2026-11-02);
- it is at or before the NSE watermark the daily run publishes (`processed/manifest.json`);
- it is in the processed cash data;
- it comes after the last session done here.

A session whose cash data is not complete waits. Development and holdout sessions are never read. Each session is recorded
(`engine_session_done`), so it is never processed twice.

**Each session then:**
1. replays two events per instrument: OPEN with unknown volume, then the CLOSE bar;
2. runs strategies, risk, orders and fills, and the exit manager for every open position;
3. reconciles positions, cash and fills;
4. writes `<home>/reports/sessions/<date>.json` and `latest_session.json` (machine-readable).

**Instruments:**
- the strategies' own lists;
- every open position;
- for research strategies, forward-period symbols with at least `forward.min_traded_value` traded that session.

**Research strategies:** none is approved today, so none runs. Their history is the forward period only, never earlier. Long
look-backs therefore produce no signal until the forward period is long enough. That is deliberate (no holdout access), not a
defect.

**EOD, not streaming:** an order decided at a session's close fills at the earliest at the next session's close print. A stop
breached at an open is triggered there and filled at that session's close. A streaming `LiveFeed` would fill on real intraday
prints; none exists.

**Scheduling:** the 21:30 Windows task runs only the daily data pipeline and is unchanged. Run `session` after it, or keep
`start --forward` running: it polls the watermark.

### Monitoring
`python -m india_quant.engine monitor` returns machine-readable JSON, also written to `<home>/monitor.json` and embedded in every
session report:
- health: `ok`, `degraded` (a reconciliation problem, a position without a working protective exit, or an exit alert) or `halted`;
- the last processed session and data freshness;
- open and managed positions with their stops, targets and trailing state;
- pending orders and active protective exits;
- realized and unrealized P&L;
- risk utilization against every limit;
- kill switch, reconciliation and the last successful recovery.

The exit code is 0 only when health is `ok`.

## Phase 3: warm-up, shadow evaluation, activation, the daily-bar model, bounded retries

### Running it autonomously
```
python -m india_quant.engine init --capital 100000                                  # once per engine home
python -m india_quant.engine start --forward --data-root ../qdata --poll-seconds 600   # background service
python -m india_quant.engine dashboard --data-root ../qdata                          # readable state
python -m india_quant.engine monitor --data-root ../qdata                            # the same, JSON (exit 0 only when healthy)
python -m india_quant.engine shadow                                                  # shadow evaluation summary
python -m india_quant.engine stop
```
`session --data-root ../qdata` does one pass and stops. Run it after the 21:30 data pipeline, which is unchanged; or keep
`start --forward` running, which waits for the pipeline's watermark. No new scheduled task was created.

**Each new session, in order:**
1. **Freshness.** The NSE watermark and the cash date are checked. Incomplete data waits; a failing session is retried, and held
   back after `forward.max_session_failures`.
2. **Shadow evaluation.** It runs in its own ledger.
3. **Activation gate.** Its table is recorded.
4. **Daily-bar execution** of every instrument's bar.
5. **Exit management, then strategies.**
6. **Reconciliation.**
7. **Report.** `reports/sessions/<d>.json` is written, the session is recorded as done (it is never processed twice), and
   `monitor.json` is updated.

### Warm-up (`engine/warmup.py`)
**Periods (protocol):** development to 2025-10-31; holdout 2025-11-01 to 2026-10-30, never read; forward from 2026-11-02.

**What a strategy evaluated at forward session D gets:**
- its last `required_bars` development sessions;
- the forward bars through D.

**Guarantees:**
- **Two permitted date ranges only.** Every read asks for exactly those ranges (a pyarrow filter), and every returned date is
  checked again: a holdout date is a hard error (`HoldoutAccess`).
- **No holdout corporate actions.** Processed prices are back-adjusted for every later split, so development bars are re-scaled
  to development-period events only.
- **No look-ahead.** Forward bars at D are re-scaled to events up to D only.
- **Index closes** come from the NSE file (v19) under the same two ranges.
- **The development warm-up is cached** in `<home>/shadow/warmup_<dev end>_<bars>.parquet` and read once.

**Look-backs:** 50 to 303 sessions per strategy (`required_bars`: the largest look-back parameter plus skip plus a margin).

**THE GAP.** The holdout year sits between the last development bar and the first forward bar. Until the forward period is
longer than a strategy's look-back, its indicators span that hole:
- a 63-session window mixes two markets;
- a 12-month momentum covers two calendar years.

Such signals are recorded with `lookback_crosses_holdout_gap: true` and never qualify for paper execution.

**Real data on 2026-11-12:** 9 forward sessions, so every strategy is still inside the gap:
- 63-session strategies are clean after about 93 forward sessions (mid-March 2027);
- 252-session ones after about 303 forward sessions.

The Nifty 200-session average used by the market filter spans the gap too.

### Shadow evaluation (`engine/shadow.py`)
**What it is:**
- **Candidates:** all 17 registered cash daily strategies (10 per-stock, 7 cross-sectional), whatever their status. All 17 are
  REJECTED today.
- **Storage:** `<home>/shadow/`, holding `shadow_ledger.sqlite` (the same hash-chained format, in a separate file) and `reports/`.
- **Isolation:** shadow never imports the broker, the order manager or the research runner for writing. A test checks this, and
  checks that no shadow record appears in the paper ledger.
- **Universe:** the 200 most traded forward symbols that session (close ≥ ₹50), plus held symbols. The research universe would
  need a 63-session median of holdout sessions.

**Every signal records:**
- strategy, version and instrument;
- time, direction and reference price;
- indicator values (the strategy's own features) and rationale;
- risk: stop distance and %, target R, holding period;
- data freshness;
- whether its look-back crosses the gap;
- `qualifies_for_paper`, with every reason it does not.

Rejections are counted by reason: insufficient history, no bar, already holding.

**Hypothetical positions** run on the same daily-bar model and costs as actual paper trades:
- entries at the next open;
- stop and target inside the bar, the stop first;
- time, the strategy's exit rule and month-start rebalances at the next open;
- size from `shadow.capital × risk_pct / stop distance`, capped at `max_notional`.

Results are reported in R and rupees, per strategy, and never mixed with actual paper results.

### Activation gate (`engine/activation.py`)
**Active means all of these:**
1. registry status `PAPER_APPROVED` or `PAPER_ACTIVE`;
2. listed in `paper_enabled`;
3. a tradable kind (per-stock daily cash);
4. not disabled by an operator.

**How it is enforced:**
- Changes are recorded (`engine_strategy_activation`).
- Every order is re-checked before the order manager routes it, so an inactive strategy's order is rejected before the broker.
- Statuses, verdicts and thresholds are only read. Shadow signals never activate anything.
- Today: 0 active research strategies. That is a normal state.
- The TEST strategy is a separate, controlled path: `allow_test_strategy`, `TEST*` instruments only.

### The daily-bar execution model (`engine/ohlc.py`, `engine/bars.py`)
The forward runtime executes one BAR per session and instrument. The broker only marks prices; the model decides every fill, and
the broker records it (`fill_at`).

| order | fill |
| --- | --- |
| market entry | next session's open + adverse cost |
| limit entry | open ≤ limit: at the open; low ≤ limit: at the limit |
| market exit | open − adverse cost |
| protective stop | open ≤ stop: at the open − adverse cost (a gap, recorded); low ≤ stop: at the stop − adverse cost; never better than the stop |
| target or partial | open ≥ level: at the open − adverse cost; high ≥ level: at the level |
| both touched in one bar | the stop is assumed first |
| trailing stop | raised from a completed session's high; in force from the next session |
| size | `participation_pct` of the previous session's volume; no previous volume, no fill |
| a missing or inconsistent open, high, low or close | the bar is refused; orders keep working |

The adverse cost is the half-spread plus slippage (cash 5 + 3 bps), on the tick against the trader. Costs come from
`india_quant.costs`. Intrabar fills are stamped at the bar's completion, with "time in the session unknown". No intraday path is
invented. The `QUOTE`, `OPEN` and `CLOSE` events of phases 1 and 2 still use the broker's own matching.

### Bounded exit retries (`engine/exits.py`, `exits.retry`)
A rejected exit is retried with a doubling backoff (`base_seconds` 60, capped at `max_backoff_seconds`). The retry budget allows
at most `max_attempts` (3) failures, and no attempt is made after `max_age_seconds` from the first failure.

**Each failure:**
- is classified (`venue_rejected`, `stale_data`, `liquidity`, `market_closed`, `policy`, `ledger_failure` or `risk_rejected`);
- gets a unique attempt id;
- is derived from the recorded orders, so the state survives restarts.

**When the budget is spent, the exit is EXHAUSTED:**
- the position stays open and is flagged `unresolved_exit`;
- an alert is recorded, and the kill switch blocks new entries;
- the protective stop is re-placed; other exits stay possible;
- nothing more is tried for that condition until an operator runs
  `python -m india_quant.engine retry-exit --position POS-… --reason "…"`. Releasing the kill switch is a separate `resume`.

### Results on 2026-11-13
- **Acceptance demonstration** (`python -m india_quant.engine demo3 --data-root ../qdata`): every step passes on controlled data
  whose holdout rows are poisoned at ₹99,999, and none of them reached anything.
- **Real forward replay, actual paper trading:** 9 sessions, 0 active strategies, 0 actual orders, reconciliation clean every
  session.
- **Real forward replay, shadow:**
  - 2,636 signals, all gap-flagged and 0 qualifying;
  - 367 closed hypothetical trades;
  - cross-sectional strategies made no selection, because the Nifty filter was off on the only rebalance session (11-02).

  Shadow results while the gap is in the look-back measure the gap, not a strategy: they are not evidence of performance.

## Red-team remediation (2026-11-14)

An independent audit found ten defects in phases 1 to 3. All ten are corrected; `tests/test_engine_redteam.py` holds one
group of regression tests per finding.

| # | Was | Now |
| --- | --- | --- |
| 1 | From 2027 every order was refused, exits included, after the stop had been cancelled | See "Exit transition" and "Calendar" below |
| 2 | An event interrupted after its record was skipped for good | See "Resumable events" below |
| 3 | Stop and risk fixed at the signal's close, fill at the next open | See "Entries at the fill" below |
| 4 | Research strategies ignored the forward runtime's `BAR` events | `CLOSE` and `BAR` both count as a completed session, evaluated once; the exit rule sees the bar |
| 5 | Sessions older than a wall-clock ledger stamp were refused as stale | A replayed event is processed at its own time; a chronology refusal fails the session |
| 6 | An entry was refused when a held symbol sorted later | See "Session order" below |
| 7 | An order left `RISK_APPROVED` by a restart was sent unchecked | Both gates are asked again before it is sent |
| 8 | Drawdown measured from starting capital | An `equity_peak` record after each session; drawdown from that peak |
| 9 | Liquidity cap per order | One budget per bar, exits first |
| 10 | Exit retry age in seconds | On daily bars: one attempt per session, age in sessions (`max_age_sessions`) |

### Calendar
- A special session listed in `config/calendar/nse.json` (2026-11-08 Muhurat, the Budget days) is a session: its bars are
  executed and orders that reduce a held position are accepted.
- Its hours are used only when the config lists them from a verified source (`{"note", "open", "close"}`). None is listed
  today, so the regular hours are NOT assumed: new risk is refused on those days ("its hours are not verified").
- `is_trading_day` and `trading_days` still mean regular sessions.
- **2027: a temporary limitation.** The config has holiday lists for 2025 and 2026 only. A date in a year with no list is
  never assumed to trade: every new entry is refused. Exits, protective stops and other reducing orders are still
  accepted, so positions can always be protected and closed. Before the first session of 2027, add NSE's official 2027
  holiday circular to `config/calendar/nse.json` (`years.2027`: holidays, special sessions, source URLs). No 2027 holiday is
  invented here.

### No new risk while a position is unprotected
A position flagged `unprotected` (no working protective exit) blocks every new entry: the engine risk gate refuses new
orders, and an entry already working is cancelled at its fill. Exits and other reducing orders are not affected, and no
existing exit is cancelled or changed by the gate. The flag is on the ledger (`engine_exit_update`), so the block holds
across a restart; it lifts when the position has a working exit again or is closed. An instrument that stops trading
keeps the flag: an operator has to act.

### Session order
The forward runtime executes a session phase by phase: every bar's open (held instruments marked at their 09:15 opens
first), then every bar's inside (15:29 marks), then exits and strategies. A 09:15 decision (an entry's fill-time check,
the daily-loss and drawdown stops) never sees a 15:29 price, and no outcome depends on the order of the instruments. Each
phase is recorded (`engine_event_stage`: `opened`, `executed`), so an interrupted session resumes at the phase it stopped
in. A single event outside the runtime (tests, the spool) runs its phases back to back.

### Research strategies: the same history as shadow evaluation
Both paths evaluate a per-stock strategy with one function, `warmup.evaluate_per_stock`, on the same inputs:
- the development warm-up: the same cached file, the same length;
- forward bars through the session, adjusted as of that session;
- the context of the NSE index (v19) read through the session, with industry labels.

The strategy sees the last `required_bars + 5` bars. A look-back that is not fully available, or that crosses the holdout
year, is not evaluated in the actual path: the decision is deferred and said once per session. Shadow evaluation still
evaluates it and records the signal as gap-flagged, so it never qualifies for paper execution. The exit rule uses the
same series and context in both paths (`warmup.exit_rule_due`); shadow used to pass it an empty context.

Before this change the actual path had forward-only, unadjusted bars and an empty context: a strategy using the Nifty
market filter could never have signalled there.

### Exit transition
A market exit that replaces the resting stop goes in this order:
1. Both risk layers are asked whether the exit would be accepted with the stop out of the way. Nothing is touched.
2. Refused: the stop stays as it is. The refusal is recorded as a rejected attempt, so the bounded retry policy counts it.
3. Accepted: the stop is cancelled (or shrunk, for a partial) and the exit is sent, in the same event.
4. If the exit is still not working afterwards, the stop is restored at once.

The broker refuses a CNC sale that, with the sales already working, would exceed the holding, and a fill that would.
A position left with no working exit is flagged `unprotected` with an alert, and health is degraded.

### Resumable events
An event has three records: received (`engine_market_event`), execution done (`engine_event_stage`), completed
(`engine_market_event_done`). An event received but not completed resumes when it is given again:
- **Execution recorded as done:** it is not run again.
- **Daily bar not yet executed:** it is executed; filled orders are not working, and the bar's liquidity budget counts the
  fills already tagged with that bar (`bar_event`).
- **Print not yet executed:** it only marks. An interrupted print never matches twice.
- **Later stages:** they derive from recorded state and deterministic ids; a recorded signal gets its order once.

A failed exit pass leaves the event incomplete. A session with an incomplete event, or an event refused as stale, out of
order or from the future, is recorded as failed and retried; it is never marked done. Events recorded before this change
have no completion record and count as complete.

### Entries at the fill
A market entry is sized and approved at the signal's close and fills at the next open. At the fill:
- the stop is put the approved distance (signal price minus planned stop) below the open, as the research simulator does;
- an entry that opens at or below its planned stop is cancelled;
- the activation gate, the engine's limits and the broker's portfolio limits are asked again at the fill price with that
  stop. The quantity is the largest that passes; the rest is cancelled; zero cancels the entry.

Limit entries and the later fills of a partly filled order keep the stop they have. This applies to the daily-bar model;
the phase 1 print matching is unchanged.

### Drawdown
The limit is still a percent of capital (unchanged, and stricter than a percent of the peak once the peak is above
capital). What changed is the reference: the recorded equity peak. The kill reason states both percentages.

### After the final verification (2026-11-14)
Four small gaps found by the final independent verification are closed:
- **Close marks before the inside pass.** Held instruments are marked at their close before any bar's inside phase, so a
  limit entry reached inside a bar, and a session resumed after a restart, decide on the same marks whatever the symbol
  order. A loss known at the close can therefore stop a limit entry inside the bar (its time is unknown); it never stops
  a fill at the open.
- **No entry fill on a session the calendar cannot vouch for.** An entry accepted earlier does not fill on a special
  session with unverified hours or on a date with no holiday list: it waits, and ages out under `max_order_age_seconds`.
- **A recorded signal without its order is finished**, not suppressed as a duplicate, when its event is given again.
- **The market filter's 200 sessions count as look-back.** A strategy that consults `market_up` while fewer than 200
  forward index sessions exist is gap-flagged in shadow and deferred in the actual path.

## Known limits

- **Execution is simulated** from the configured assumptions (`config/paper/execution.json`). There is no bid/ask history: the
  spread is modelled when a print has no book, and fills say so (`modelled_spread`).
- **Daily bars have no intraday path.** The model is deterministic and adverse: the stop first when both levels are touched,
  and intrabar fills are stamped at the bar's completion.
- **Cash equities only.** Futures and options are refused by the eligibility gate, and long positions only are managed.
- **No research strategy is approved, so no research strategy trades.** Shadow evaluation monitors all 17; until the forward
  period outgrows each look-back, their signals cross the holdout gap and do not qualify.
- **The shadow universe is the top 200 by one session's traded value**, not the research liquid200 (which needs holdout
  sessions).
- **One engine and one account per home.**
- **The calendar ends with 2026.** From 2027 new entries are refused until NSE's 2027 holiday circular is added; exits
  work. Special sessions take no new risk until their hours are recorded from a verified source.
- **A research strategy with a look-back of N sessions acts only after N + 1 forward sessions** (mid-January 2027 for the
  shortest, about 50 sessions), and therefore only once the 2027 calendar is in place.
- **A stop breached at the close with its market exit refused** cannot have a stop re-placed above the price: the position
  is flagged `unprotected` until the retry is accepted.

## Before a broker can be connected

1. A `LiveFeed` implementation for an authorised market-data source: timestamps, instrument mapping, and reconnect and gap
   handling.
2. A broker adapter that implements the broker's submit, cancel, modify and fills, with order-id mapping. It also needs the
   broker's own order statuses and rejections mapped onto the order states, and reconciliation of positions and cash against
   the broker's reports.
3. Derivatives sizing and exits; short positions.
4. A decision under `docs/VALIDATION_PROTOCOL.md` that a strategy passed its gates (`PAPER_APPROVED`), and a period of forward
   paper results.
5. A deliberate, reviewed change of `LIVE_TRADING_ENABLED`. It is out of scope today.
