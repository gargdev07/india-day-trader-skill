# Intraday paper runtime

The runtime takes live (or recorded) Kotak Neo ticks and paper-trades them: simulated orders, simulated fills. Nothing is ever sent to a broker. The daily engine (`../paper_engine`), its ledger, `qdata` and the 21:30 run are untouched; this runtime keeps its own home, `../paper_intraday`.

Live sessions use Kotak's online quote stream. The existing `../qdata`
history is read locally to select and classify symbols. The recorder fetches
the current Kotak instrument master to resolve stream tokens. Starting the
live paper runtime does not download old NSE bhavcopies. See
`docs/DATA.md` for the role of historical data.

## Pipeline

| Stage | File | What it does |
|---|---|---|
| Raw frames | `india_quant/broker/journal.py` | The recorder's append-only journal. Every frame is kept and is the record of truth. |
| Decode | `india_quant/broker/kotak/protocol.py` | Kotak's native_batch packets become broker-neutral `Tick`s. |
| Normalize | `india_quant/intraday/ticks.py` | Converts exchange time (unit and offset from `config/intraday/intraday.json`) and maps tokens to NSE symbols (`InstrumentMaster`). |
| Universe | `india_quant/broker/universe.py`, `runtime.InstrumentMaster` | Each symbol's class (EQUITY, ETF, INDEX, …: docs/MARKET_FEED.md) comes from the universe written into the journal's meta. A strategy trades only its `instrument_classes`: EQUITY by default. An ETF, an index or an UNKNOWN instrument still gets its candles built and stored, but they never reach the strategy. |
| Validate | `ticks.TickValidator` | Accepts or rejects each tick with a reason:<br>• rejected: unknown instrument, malformed (price, crossed book, outside the bands), no exchange time, from the future, duplicate, out of order (trade time or cumulative volume going back);<br>• accepted ticks are classed as a trade or a book update, and fresh or stale. |
| Normalized log | `<home>/normalized/<date>/<journal>` | One line per tick: the decision and where it came from (file, line, packet). It is regenerated identically on replay. |
| Candles | `india_quant/intraday/candles.py` | 1, 5 and 15 minutes from the session open, decided by exchange time:<br>• volume from cumulative-volume differences, so no double counting;<br>• late ticks are counted and never applied;<br>• gaps are flagged, never filled;<br>• special sessions without verified hours make no candles;<br>• completed candles are stored once (`<home>/candles/<date>.jsonl`), and a mismatch on rebuild is reported. |
| Strategies | `india_quant/intraday/strategies.py` | Timeframe compatibility is explicit:<br>• daily research strategies are never loaded here;<br>• a candle strategy sees only completed candles of its own timeframe;<br>• it refuses candles marked `feed_outage` or `stale_ticks`, and refuses with no fresh quote;<br>• every signal records its price and data-quality status. |
| Engine | `india_quant/engine/engine.py` (shared) | The daily engine's class in its own home, with the same risk limits, read unchanged: activation gate, OMS, two risk layers, unprotected-position gate, kill switch, exit manager, reconciliation, hash-chained ledger. A `CANDLE` event triggers strategies only; nothing executes on it. |
| Execution | `india_quant/paper/broker.py` (shared) | Fills on QUOTE prints with the touch line:<br>• 500 ms latency;<br>• the far side of the book plus slippage;<br>• fill size capped by the displayed quantity (partial fills);<br>• stops and the 15:15 MIS square-off. |
| Runtime | `india_quant/intraday/runtime.py` | `feed()` takes every journal entry, live or replayed. A restart replays the day's journals first:<br>• the engine refuses what it already processed;<br>• strategies rebuild their history from those candles;<br>• nothing is duplicated. |
| Telemetry | `<home>/telemetry.json` | Contents:<br>• feed state and outages;<br>• **every subscribed instrument's status**: not acknowledged, acknowledged with no tick, rejected ticks only, silent N s, or live;<br>• last tick per instrument with lag; candle freshness;<br>• strategy evaluations and signals; orders, rejected orders and activation-gate rejections; fills, labelled SIMULATED;<br>• positions, unprotected positions, positions without a fresh quote;<br>• P&L and costs; risk use; reconciliation; the universe; errors and recovery.<br><br>`health` is `ok` only when none of these holds:<br>• the engine is degraded;<br>• a position is unprotected or blind;<br>• the feed is disconnected;<br>• in market hours, no subscribed instrument had an accepted tick for 60 s, or a subscription is unacknowledged after 30 s;<br>• a candle was rebuilt differently. |
| Session verdict | `india_quant/intraday/session_report.py` | COMPLETE only when all of these hold:<br>• feed coverage;<br>• the measured exchange-time unit;<br>• a classified universe;<br>• the ledger hash chain;<br>• **live = fresh replay** on every trading event;<br>• the candle oracle;<br>• reconciliation, with no position left open;<br>• final health.<br><br>Otherwise INCOMPLETE, with the reasons. |
| Kotak orders | `india_quant/broker/orders.py`, `broker/kotak/dryrun.py` | **Dry run only.** Builds and parses Kotak's documented order requests, and imports no network module (a test checks this). An accepted response is never a fill, and a 5xx or timeout is UNKNOWN. |

## Run it

```bash
python -m india_quant.intraday demo
```
The offline acceptance demonstration: a synthetic Kotak recording through the whole pipeline, a crash at a journal boundary, a crash in the middle of a fill, and a stale-data refusal. It checks 10 criteria.

```bash
python -m india_quant.intraday replay --date 2026-11-16 --finish
```
Replays a day recorded by `python -m india_quant.broker.kotak record`. The run is deterministic.

```bash
python -m india_quant.intraday live --top 50 --data-root ../qdata --until 15:40
```
Logs in at hidden prompts in your terminal, records, and paper-trades the recording live. The terminal and machine must stay up. A restart the same day replays the earlier journals first.

```bash
python -m india_quant.intraday telemetry
```

```bash
python -m india_quant.intraday session-report --date 2026-11-16
```
The end-of-day verdict (COMPLETE / INCOMPLETE). It is read only on the live homes; the replay it compares against runs in a temporary folder.

```bash
python -m india_quant.intraday research --top 40
```
The research candidates on Yahoo's last 60 sessions of 5-minute bars (cached in `../intraday_research/yahoo5m`). Research only: it approves nothing.

The proofs (docs/PROOF_AND_VALIDATION_REPORT.md):

```bash
python -m india_quant.intraday crashtest
```
Kills the process at 12 lifecycle points, restarts it, and checks every invariant against an uninterrupted run.

```bash
python -m india_quant.intraday oracle --date 2026-11-16
```
Rebuilds every stored candle independently from the normalized log.

```bash
python -m india_quant.intraday perf
```
A synthetic full session: report time and memory, runtime throughput.

The live-session procedure is in docs/KOTAK_LIVE_SESSION_RUNBOOK.md.

## Strategies

**Reuse of the 38 registry strategies:**
- The 34 daily strategies decide on completed daily bars (per-stock, cross-sectional, futures, options). They never run on intraday candles: their signals, holding periods and validation are daily, and moving them to 5-minute data would be a new, untested strategy.
- The 4 registry intraday strategies (`orb_15m`, `vwap_reclaim`, `intraday_mean_reversion`, `gap_and_go`) are REJECTED or RESEARCH. Their research had no usable intraday history, so the runtime does not load them.
- What is reused: the engine's activation gate, risk limits, OMS, exits, costs (`india_quant.costs`, `cash_intraday`) and NSE's tick grid.

**Candidates in this runtime** (`config/intraday/intraday.json`). All are **UNAPPROVED**: the activation gate rejects every order they ask for, and their signals are recorded for forward tracking.

| Id | Hypothesis | Entry | Stop / exits | No trade when |
|---|---|---|---|---|
| `intraday_orb` | The first 15 minutes' high, once broken, starts a move | The first 5m close above the range high | Range low | A breakout already happened today |
| `intraday_orb_volume` | A breakout of a normal-width opening range on heavy volume means buyers have control | The first 5m close above the 15-minute range, on ≥ 1.5× the range's mean volume, by 13:30 | Range low; target 2R; time exit 15:10 | The range is under 0.3% or over 2.5% wide; a flagged or volume-less range candle; not the first breakout |
| `intraday_vwap_reclaim` | Selling absorbed below the session VWAP drifts back through it | After 09:45 and by 14:00: a rising 5m candle closes back above the session VWAP, after a close ≥ 0.4% below it within 6 candles | Lowest low of those candles; target 1.5R; time exit 15:10 | Risk under 0.2% or over 2% of the price; missing volume; flagged candles |

Each candidate's decision is a pure function of the completed candle and the history before it (`strategies.orb_volume_rule`, `vwap_reclaim_rule`). The live runtime and the research harness call the same function. `tests/test_strategy_research.py` checks the following:
- **Look-ahead:** replacing every later bar with noise changes no earlier decision (40 random walks, each rule).
- **The harness's conservatism:** entry at the next bar's open plus slippage; a bar touching both the stop and the target counts as the stop; a gap through the stop exits at the open; the time exit is at 15:10; NSE intraday costs apply on both orders.
- **The verdict:** fewer than 100 trades is "insufficient evidence", whatever the mean.
- **The gate:** the candidates load, and the activation gate never lets them trade.

**Historical result** (`research --top 40`, 2026-11-15):
- **Data:** Yahoo, 60 sessions to 2026-11-13. The universe is the 40 classified equities with the largest traded value on 2026-11-13; SILVERBEES was skipped as an ETF.
- **Biases:** today's most traded names, and Yahoo's 09:15 bar has no volume (research allows that one missing volume; live does not).

| Candidate | Trades | Win rate | Avg R gross | Avg R net | Net 90% range | Verdict |
|---|---|---|---|---|---|---|
| `intraday_orb_volume` | 293 | 40.6% | −0.02 | −0.11 | −0.20 to −0.02 | **no edge** |
| `intraday_vwap_reclaim` | 645 | 34.7% | −0.17 | −0.28 | −0.34 to −0.21 | **no edge** |

Neither candidate is profitable after costs on this sample. They stay unapproved. They keep running in the paper runtime only so their forward signals are recorded.

**Strategy approval criteria** (all required; none is met by any intraday strategy today):
1. A written hypothesis, with entry, exit, stop, sizing, costs, slippage, data-quality and no-trade rules, implemented as a pure rule with look-ahead tests.
2. Historical evidence: at least 200 trades across at least 2 distinct market regimes, on data not used to choose its parameters. The net mean's 90% resampled range must be above zero after NSE costs and slippage, and the edge must not depend on one month or one symbol.
3. Forward paper evidence: at least 20 COMPLETE live paper sessions (session-report), tracked separately from the backtest. The forward net R must be consistent with the historical range.
4. An independent review of the code and the evidence, then a registry status change by a person. No code path approves a strategy.

## Before trusting live results

### Execution evidence revision (21 December 2026)

The current intraday simulator explicitly records an unresolved trade when a bar is absent after entry, including at
the scheduled square-off. It no longer substitutes the last observed close or assumes that stops and targets were not
hit during a data gap. The summary cannot offer positive evidence when such trades remain; the registry simulation
raises unless the caller explicitly collects unresolved records. The protected entry price is capped at the marketable
limit, consistent with the paper broker. The previously preregistered E00335 execution is retained only for historical
reproduction. Existing reports are not rewritten or represented as results from this revision.

The saved B3 historical results show that six of seven legacy rules lost money even before fees; the exploratory
gap-and-go result did not establish independent evidence. The saved as-traded afternoon report (19 December) also
shows a conditional gross loss of Rs 1,913.26, net loss of Rs 4,370.31, and 88 unresolved outcomes across 446 resolved
trades. Relaxing the approval threshold cannot turn these into an evidenced edge. A separate fixed relative-strength
hypothesis is registered for development-only evaluation; it is not approved or represented as a completed test.

### Cost-aware retest: new development candidate (21 December 2026)

The original opening-range breakout takes the first break, often pays fees for a trade that never reaches its target,
and offers no demonstrated net expectancy. The B3 archive shows the mean-reversion rule losing 0.233R before fees
and another 0.316R from charges; its 1 ATR stop leaves little room for execution costs. Do not cure these observations by
reducing fees artificially or relaxing the approval threshold.

`india_quant/research/intraday_retest.py` implements a separate fixed 30-minute range breakout followed by its first
bullish retest by 11:00, with a midpoint stop, 2R reference target and an estimated 20% cost-to-risk budget. It uses the
shared next-open simulator. Three preregistered exploratory batches read all 41 existing Yahoo cache files, covering
18 August–13 November 2026 (60 distinct sessions); no new data download or network call was needed. Aggregate results
are trade-weighted across the separate reports (approximate because individual reports round their means):

| Execution | Rule | Resolved trades | Unresolved | Gross R/trade | Fee R/trade | Net R/trade |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3 bps | ORB15 control | 1,258 | 19 | -0.0269 | 0.1325 | -0.1593 |
| 3 bps | Cost-aware retest | 65 | 2 | +0.1332 | 0.0523 | +0.0808 |
| 10 bps | ORB15 control | 1,258 | 19 | -0.2103 | 0.1173 | -0.3277 |
| 10 bps | Cost-aware retest | 65 | 2 | +0.0630 | 0.0505 | +0.0124 |

The remaining 21-name batch was negative under stress (-0.0243R), despite the positive pooled mean. These are
independent instrument simulations, not a portfolio, on an already-studied, short, unaudited Yahoo sample; correlated
signals and two unresolved outcomes prevent an approval inference. Both fixed rule regression tests pass. The candidate
is not in the active registry. The original rejected strategies and their evidence remain intact. Full audited-parquet
relative-strength evaluation was attempted with isolated startup and a Python networking audit guard, but external IDE
telemetry was blocked by the execution environment; no complete relative-strength report was produced.

### Follow-up: redesign and bounded historical replay (21 December 2026)

The fixed retest was replayed on two-stock batches using the existing Kotak data from January–June 2025, covering
all eight preregistered stocks. 984 stock-sessions had a daily reference; 973 were usable and 11 were unavailable.
The retest generated only two resolved trades (+0.1734R base, +0.1049R stressed). It materially undertrades this
earlier sample: this is insufficient evidence, not chronological validation. No thresholds were changed.

The cash-cache redesigns used all 41 cached files and both cost scenarios. VWAP trend pullback produced 2 trades,
-1.0699R base / -1.1019R stress. Failed breakdown produced 2 trades, +0.4364R base / +0.3473R stress, including one
losing trade. The latter is interesting but too sparse to establish an edge. A bounded relative-strength run on
January–June 2025 completed 52 trades (-Rs 427.45 base, -Rs 1,098.97 stress), beating both controls on total net
but losing money itself. The full previously preregistered run is still incomplete. These are development results,
not independent qualification. The Strategy Centre and Release readiness expose the candidate rules and evidence
through a separate read-only research shelf; none is registered for orders or promoted.

### Independent qualification freeze (21 December 2026)

The retest, VWAP pullback and failed-breakdown rules are source/config fingerprinted for a prospective 22 December
2026 to 30 June 2027 assessment. The existing 200-trade, two-regime and 20 complete forward-paper-session rules are
retained; evaluation additionally uses day-cluster bootstrap, stress execution and leave-one-symbol/month checks.
The initial 16–20 November diagnostic had zero full 75-bar usable stock-sessions; the previously documented Kotak
history truncates after 15:10. A separate amendment was frozen before the prospective start to require the 72 execution
slots through the scheduled exit, retaining the original report. The amended diagnostic recovered 28 of 40 stock-sessions
and all five index regime dates, but produced zero qualifying trades in any candidate. Neither diagnostic qualifies a strategy.

`python -I -S research/intraday_qualification_execution_window.py prospective` evaluates all completed dates available
locally, checks the frozen hashes and writes a dated read-only report (no overwrite, downloads, orders or activation).
The current report is awaiting prospective data. No actual forward paper evidence or independent human review has been
verified. A negative or insufficient completed assessment is not an approval and must not cause parameter tuning on the
frozen prospective window. The dashboard's candidate dossier displays the qualification checks separately from development.

- **Exchange-time unit:** `config/intraday/intraday.json` `exchange_time` is **assumed** (Unix seconds) until a recorded session's report measures it.
- **Strategies:** only the TEST breakout (TEST* instruments) can place paper orders. Every research candidate's orders are rejected by the activation gate, so a Monday session on real names records signals and rejections, and no paper fills.
- **Fill model:** fills are modelled on the touch line. Queue position and hidden liquidity are not known. Every fill is SIMULATED; none is an exchange fill.
- **Not built:** broker order transmission, the order-update stream connection, and broker reconciliation over the network (docs/BROKER_SAFETY_SPEC.md).
