# Proof and validation report: Kotak recorder, intraday paper pipeline, dry-run order adapter

## Completion pass, 2026-11-15 (Sunday)

This section supersedes the 2026-11-14 readiness summary at the end of this report. Sections 1–6 below it remain the record of the first campaign.

### Baseline (inspected)

| Item | Value |
|---|---|
| Git | `main` at `02ebc9f`, level with `origin/main`. Nothing staged. Before this pass: 5 modified tracked files plus the untracked `broker/`, `intraday/`, `config/intraday/`, 4 docs and 3 test files, all from the first campaign |
| Tests before this pass | 857 passed (the last full run of the first campaign; the code was unchanged until this pass began) |
| Daily engine | pid 33000 running since 2026-11-14 13:35, heartbeat current, ledger 18 events, hash chain intact |
| Scheduled task | "INDIA QUANT daily forward run" (21:30). The SHA-256 of its exported definition, `B49F1E55…8009`, was the same at the start and at the end of this pass |
| Approvals / live | None approved; `LIVE_TRADING_ENABLED = False` |
| Intraday homes | `../paper_intraday` and `../market_feed` do not exist (nothing has run live) |

**Documentation against code:**
- Discrepancies found and fixed:
  - The runbook's preflight (`record --force`) could not prove reconnection or resubscription. Its journal would also have landed in the day's recording folder.
  - `--top 50` was documented as "EQ symbols", and the EQ series includes ETFs.
  - The loader's exclusion message described the four registry intraday strategies as daily strategies.
- **The Kotak-Neo/Kotak-neo-api-v2 repository is now disabled on GitHub.** The current official sources (the Kotak-Neo/Kotak-Neo docs and kotak-neo-python) were re-read.

### Defects and gaps closed in this pass (each with tests)

| # | Defect or gap | Fix | Tests |
|---|---|---|---|
| C1 | **ETFs were traded as stocks.** On 2026-11-13 the top 50 by traded value included LIQUIDBEES, GOLDBEES and SILVERBEES (EQ series, INF ISINs). Nothing classified instruments | `broker/universe.py` classifies from NSE's ISIN and series, with a reason for each instrument. An unknown instrument is never a stock. The universe is written into every journal's meta; strategies trade only their `instrument_classes`; `--top` skips non-equities | `tests/test_universe.py` (23), `test_proof.ScripMaster.test_an_etf_…`, `test_completion.UniverseInTheRuntime` |
| C2 | A subscribed instrument that never ticked had no status, and a connected socket with no data could report health `ok` | Every subscription has an explicit status. In market hours, health degrades when no subscribed instrument has had an accepted tick for 60 s, or when an acknowledgement is overdue (30 s). A reconnect needs fresh acknowledgements | `test_completion.SubscriptionsAndFeedIntegrity` (5) |
| C3 | After a timeout, the dry-run router released a resend when the tag was absent from the order book. Kotak does not document the tag as preserved or unique | `orders.lookup_unknown`: FOUND / ABSENT / AMBIGUOUS. While the tag is unverified, a lookalike order (same symbol, side and quantity) makes the outcome AMBIGUOUS, and a missing order book is never ABSENT | `test_R7_…`, `test_an_unknown_outcome_is_looked_up_never_blindly_retried` |
| C4 | The dry run validated neither lot size, freeze quantity, segment, the instrument's own tick, nor an integer quantity | All are validated | `test_order_validation_lots_freeze_segment_and_instrument_tick` |
| C5 | No end-of-day verdict combined feed, determinism, candles and reconciliation | `intraday session-report`: COMPLETE / INCOMPLETE | `test_completion.SessionReport` (4) |
| C6 | The candle oracle reported false differences for candles still open when the data ended early | `upto`: only candles closed by the end of the data are compared | Same |
| C7 | No closed-market check could prove reconnection, resubscription or redaction | `kotak preflight`: 12 checks, a deliberate disconnect, and a secret scan; its own journal folder | `tests/test_preflight.py` (6) |
| C8 | The scrip master accepted a non-numeric or zero token as a match | Refused as malformed | `test_scrip_master_malformed_ambiguous_and_details` |

Two defects in this pass's own new code were caught by its tests before they could matter:
- the preflight summary counted a check that never ran as a pass;
- the session report's determinism comparison ignored order modifications and trailing-stop updates.

### Kotak documentation (re-verified 2026-11-15)

**Confirmed:**
- place, modify (`vd`, `tk`) and cancel paths and fields;
- validity DAY or IOC only; bracket and cover orders discontinued on the Trade APIs from 1 Apr 2026;
- the `ig` tag echoed as `GuiOrdId`, with no documented rules;
- the feed: `feedUrl` from the login; auth replies 1117/1119/1120; subscription acknowledgement 1109, not guaranteed before the first tick; at most 3,000 tokens; no application ping; resubscribe after reconnect; prices are raw / divider.

**Unknown** (docs/BROKER_SAFETY_SPEC.md; runbook §5):
- the exchange timestamp unit;
- the scrip master columns;
- the full `ordSt` list;
- numeric rate limits;
- freeze quantities;
- session lifetime;
- the funds endpoint;
- any multi-day stop.

**The one-day stop validity is confirmed:** an overnight position has no broker-side protection, so none is permitted.

### Closed-market preflight: outcome (run 2026-11-16 00:46 IST, against Kotak)

`python -m india_quant.broker.kotak preflight --symbols RELIANCE,TCS --index "Nifty 50"` was run in your own terminal, with the credentials typed at hidden prompts. Result: **PREFLIGHT PASSED: all 12 checks.** The report is `../market_feed/kotak/preflight/2026-11-16/preflight-004710.json`.

**Login, first attempts:**
- The first three attempts were refused with a bare `HTTP 400`. The login had sent the TOTP only after the MPIN prompt, so the code could be stale on arrival. The mobile number was not normalised to `+91…`, and Kotak's error body was not shown.
- Fix (C9):
  - the TOTP is asked last and sent at once;
  - the mobile is normalised;
  - inputs are checked before sending;
  - the whole error body is printed, with typed values blanked.
- Tests: `test_market_feed.LoginInputs` (5).
- The next attempt logged in.

**What the preflight established on Kotak itself:**

| Item | Evidence |
|---|---|
| Login and session | base URL `https://e43.kotaksecurities.com`; `feedUrl` **returned by MPIN validate** (`wss://sfeed.kotaksecurities.com/apifeed`) |
| Socket authentication | **1119 then 1117**, each with dividers for exchanges 1–10 (100, or 10,000,000 for exchanges 3 and 7) |
| Acknowledgements | 1109 `SUBSCRIBED` with per-key trading symbols: `nse_cm|2885` → `RELIANCE-EQ`, `nse_cm|11536` → `TCS-EQ`; the index acknowledged as `nse_cm|Nifty 50` → `Nifty 50-IN`. They arrived **after** the first snapshot packets, as the doc warns |
| Reconnect | The deliberate close was followed by reconnect, re-authentication, resubscription and re-acknowledgement within 1.3 s |
| Price scaling | **VERIFIED on real packets:** the snapshot gave RELIANCE 1339.70 and TCS 2407.50, exactly NSE's 13 November closes in qdata. Nifty 50 25144.30 |
| Scrip master | 10,090 `nse_cm` rows, 80 columns. Among them: `pSymbol`, `pTrdSymbol`, `pGroup`, `pExchSeg`, **`pISIN`** (RELIANCE `INE002A01018`, which agrees with NSE; LIQUIDBEES `INF732E01037`, an ETF), `pInstType`, `dTickSize` (RELIANCE 10, LIQUIDBEES 1: consistent with paise), `lLotSize`, `lFreezeQty` (RELIANCE 67,662), `iMaxOrderSize`, `dHigh/LowPriceRange` (circuit bands in paise, matching `pCreditRating` "1205.80-1473.60"), `CASEligible` |
| Timestamps | Closed market: last-trade time 0 (never), last-update time 1794508200 (2026-11-13 00:00 IST if Unix seconds). **Not conclusive**: the unit stays assumed until Monday's report measures it |
| Secrets | None in the journal, meta, universe or report |

**Still not validated:** live ticks in a trading session, the timestamp unit, and tick rates. These are PENDING the Monday session.

### Strategy work

- Two research candidates were added (`intraday_orb_volume`, `intraday_vwap_reclaim`): pure rules with look-ahead tests, unapproved, and blocked by the activation gate.
- On 60 Yahoo sessions of 5-minute bars, across 40 classified equities, **both lose after costs**:
  - ORB-volume: −0.11 R per trade over 293 trades;
  - VWAP reclaim: −0.28 R per trade over 645 trades.
- Details and the approval criteria are in docs/INTRADAY.md. No strategy is profitable on the evidence available, and none is approved.

### Final regression and verification

| Check | Result |
|---|---|
| Full suite (`python -m pytest -p no:cacheprovider`), after the last change (the login fix) | **915 passed** (10 min 27 s). Before the login fix: 910 passed. Earlier runs in this pass each failed until fixed:<br>• 907 passed with 3 failures: the em-dash repository rule in two new docs, and the demo and loader tests encoding the old strategy list and exclusion wording;<br>• 909 passed with 1 failure, the same loader test. |
| New test files | `test_universe` (23), `test_completion` (12), `test_preflight` (6), `test_strategy_research` (10), plus 2 new tests in `test_proof` |
| Crash matrix (`python -m intraday crashtest`) | 12 of 12 points pass; all invariants hold, including "unprotected never reported healthy" |
| Demo (`python -m intraday demo`) | All 10 criteria pass |
| Mutation checks on this pass's code (scratch copy, never the repository) | **20 of 20 caught**:<br>• ETF as equity, stale listing, shared token, ISIN check digit;<br>• strategy class ignored;<br>• unacknowledged subscription, silent connected feed, stale acknowledgements after reconnect;<br>• unverified tag trusted, freeze quantity, lot size;<br>• check not run counted as a pass, no forced disconnect, secret scan off;<br>• determinism always true, open MIS ignored;<br>• both-touched counted as the target, entry at the signal close, second ORB breakout, look-ahead to the next bar.<br>The first campaign's 19 mutations were not re-run. |
| `git diff --check` | Clean |
| Credentials, personal information, local paths in the changed files | None found (pattern scan) |
| EOD engine compatibility | No daily-engine, engine or paper-broker file was changed in this pass. All daily-engine tests pass in the full suite. The 1,313-record comparison of the first campaign stands |
| Daily engine pid 33000 | Running, untouched; ledger 18 events; hash chain re-verified read only |
| Scheduled task (21:30) | Definition hash unchanged |
| Strategy approvals | None. The new candidates are rejected by the activation gate (`test_the_candidates_are_loaded_but_never_approved`) |
| Live trading / real orders | `LIVE_TRADING_ENABLED = False`; the dry-run module has no network code (test) |
| Git | Nothing staged, committed or pushed |

### Final status

| Component | Status |
|---|---|
| Offline recorder | VERIFIED |
| Kotak authentication | VERIFIED (preflight, 2026-11-16 00:46 IST) |
| Kotak subscription | VERIFIED (subscribe, acknowledge, forced reconnect, resubscribe) |
| Actual live ticks | PENDING (Monday 16 November session) |
| Instrument classification | VERIFIED (NSE listings; Kotak's real scrip master carries pISIN, which agrees) |
| Tick processing | VERIFIED (offline; real snapshot packets decode at the right prices; live tick flow PENDING) |
| Candle construction | VERIFIED |
| Intraday paper execution | VERIFIED |
| Crash recovery | VERIFIED |
| Telemetry | VERIFIED |
| Strategy validation | PENDING: no candidate shows an edge; none approved |
| Broker order updates | NOT IMPLEMENTED |
| Broker reconciliation | NOT IMPLEMENTED |
| Exchange-side protection | NOT IMPLEMENTED |
| Real order submission | DISABLED |

---

Status as of 2026-11-14 (a Saturday). Every row below was produced by a command or test that was run and whose output was read. **Nothing here was run against Kotak:** no credential was used and no connection was made. So no row is marked VERIFIED where live evidence is needed, and an offline result is never counted as a live verification.

## Status key

| Status | Meaning |
|---|---|
| **VERIFIED** | Proven directly. The capability is fully exercised offline: it does not depend on Kotak's behaviour, or the Kotak side is our own documented request. |
| **OFFLINE ONLY** | Proven on synthetic or fixture data that follows Kotak's documentation. Real packets may still differ. |
| **PENDING KOTAK** | Needs a real Kotak session. The runbook gives the exact check. |
| **PENDING BROKER** | Needs broker-side evidence or Kotak's written confirmation. |
| **NOT IMPLEMENTED** | The capability does not exist. |
| **FAILED** | A defect was found. Every FAILED item found in this campaign was fixed and given a regression test (section 2); none remains open. |

## 1. Baseline (inspected, not taken from earlier reports)

| Item | Value | How |
|---|---|---|
| Git | HEAD `02ebc9f`; 11 uncommitted paths (engine edits, new `broker/`, `intraday/`, tests, docs, config); nothing staged | `git log -1`, `git status` |
| Daily engine | pid 33000 running, health OK, last session 2026-11-13, 0 positions, ledger 18 events, `verify`: no problems | `python -m india_quant.engine dashboard`, `verify` (read-only) |
| Strategy approvals | 38 registered: 35 REJECTED, 3 RESEARCH, **none approved**; `paper_enabled` = [] | `registry.status` over `registry.keys()` |
| Live trading | `india_quant.safety.LIVE_TRADING_ENABLED = False` | Read in code and in a test |
| Intraday home | `../paper_intraday` (default; does not exist yet); config `config/intraday/intraday.json` | `ls`, the file |
| Entry points | Recorder: `python -m india_quant.broker.kotak record / report / resolve`. Runtime: `python -m india_quant.intraday demo / replay / live / telemetry / crashtest / perf / oracle`. Dry run: `india_quant.broker.kotak.dryrun.DryRunRouter` | `--help` |
| Test suite before this campaign | 822 passed | Earlier full run |

## 2. Defects found by this campaign (all fixed, each with a regression test)

| # | Defect | Effect before the fix | Fix | Regression test |
|---|---|---|---|---|
| R1 | The tick validator kept the previous day's cumulative volume | Every tick of the next session was rejected as "out of order" (multi-day runtime or replay) | Per-instrument state resets on a new exchange date (`intraday/ticks.py`) | `test_proof.Regressions.test_R1_…` |
| R2 | The candle pre-open volume baseline was not keyed by date | The next day's first candle had volume 0 instead of 500 | Baseline keyed by (instrument, date) (`intraday/candles.py`) | `test_R2_…` |
| R3 | A packet with `bitmask_length` ≠ 0 was decoded at the full layout's offsets | A partial-update packet would be read as wrong prices | Refused as a decode problem; the raw frame is kept (`kotak/protocol.py`) | `test_R3_…` |
| R4 | An unknown server text message was journaled verbatim | A server echo of the sid or a token would be written to the journal | Unknown and invalid text is journaled with the session's secrets blanked; auth-failure messages are redacted on every path (`kotak/feed.py`, `KotakSession.redact`) | `test_R4_…`, `test_R4b_…` |
| R5 | Dry-run modify put the trading symbol in `tk` | Kotak's doc defines `tk` as the instrument token (pSymbol) | `OrderRequest.token`; modify refuses without it | `test_R5_…` |
| R6 | Dry-run accepted prices off the NSE tick grid; the protection cap used binary floats (1000 × 1.005 → 1004.90) | Off-tick requests; a cap one tick too low | Tick-grid check (`strategy.sim.tick_size`); the cap computed in Decimal and rounded inward | `test_R6_…` |
| R7 | Dry-run router accepted the same tag twice | A duplicate submission after a timeout | One submission per tag; `release()` only when the broker's order book lacks the tag | `test_R7_…` |
| R8 | **On restart the paper broker had no quotes** (quotes are not ledger records, and replayed quotes are refused as duplicates) | Found by the crash matrix: a crash anywhere between a candle being stored and the order reaching the broker **lost the entry** (the broker rejected it for "no quote"), and a later, different trade happened | `PaperBroker.restore_quote()` (marks only: no match, no stop, no write), called for refused duplicate quotes | `test_R8_…` and the crash matrix |
| R9 | The candle store did not load its day file on restart | A restarted run appended a second copy of each candle it rebuilt | The store loads the day before adding | `test_R8_…` |
| R10 | The normalized log marked a tick "late" if it was late for any timeframe | Found by the candle oracle: the log could not explain trades the 5m and 15m candles correctly took | Lateness recorded per timeframe | `Pipeline.test_an_independent_oracle_…` |
| R11 | An open position whose quotes stopped was not flagged | An outage could leave a blind position looking healthy | Telemetry `positions_without_fresh_quote`; health `degraded` | `test_R9_…` |

## 3. Claim-to-evidence matrix

### 3.1 Authentication and session

| Claim | Status | Evidence |
|---|---|---|
| The login request (two steps, URLs, headers, bodies) is built as Kotak documents | OFFLINE ONLY | `test_market_feed.Session.test_two_step_login_and_what_it_sends` (fake HTTP) |
| Credentials are read only at hidden prompts; never from the environment or the command line | VERIFIED | `EndMarkerAndCredentials.test_every_credential_is_read_hidden_…` (getpass called 5 times, `input()` never, environment ignored), `test_the_cli_reads_no_credential_from_the_environment` |
| Secrets never appear in `repr`, exceptions, journals, status files, reports or unknown-message logs | VERIFIED (offline paths) | `test_secrets_never_in_repr_or_errors`, `test_login_errors_never_repeat_what_was_typed`, `test_records_frames_writes_status_and_keeps_no_secret`, `test_R4`, `test_R4b`; mutation tests (scrub off, mask off) caught |
| The UCC is masked and the mobile never shown | VERIFIED | `test_repr_masks_the_ucc_and_never_shows_the_mobile` |
| Kotak actually accepts this login and returns `feedUrl` | PENDING KOTAK | Runbook §1 |
| Session lifetime, automated TOTP permitted | PENDING BROKER | Runbook §5 Q1 |

### 3.2 Protocol (native_batch)

| Claim | Status | Evidence |
|---|---|---|
| Header, index (87 B), mini (54 B), picture (144 B + 16 B rows), status (16 B), auction (48 B) are decoded at the documented offsets | OFFLINE ONLY | Packets built byte by byte at the doc's offsets: `test_market_feed.Protocol.*`; the SDK's struct formats agree. Mutation tests (wrong field width, divider 1) caught |
| Every packet one byte short is a decode problem, not a misread | VERIFIED | `ProtocolBoundaries.test_every_packet_one_byte_short_is_a_problem` |
| Frame splitting: empty, 1 byte, a length below the header, a length past the frame, header-only frames in a batch | VERIFIED | `test_frame_splitting_edges` |
| Depth levels 2, 4, 8, 16; a short depth packet | OFFLINE ONLY | `test_depth_levels_2_and_16_use_the_counts`, `test_touch_line_reads_one_bid_and_one_ask`, `test_depth_rows_and_a_short_packet` |
| Price dividers come from the auth reply (default 100); a late 1117 keeps them | OFFLINE ONLY | `test_divider_from_auth_and_the_default`, `test_scaling_unusual_text_…`, `test_a_late_auth_reply_…` |
| Partial-update packets (bitmask ≠ 0) are refused | VERIFIED | R3 |
| Malformed text and unknown messages are journaled without crashing or leaking | VERIFIED | `test_malformed_text_…`, R4 |
| Exchange-timestamp **unit and epoch** | PENDING KOTAK | Assumed Unix seconds (`config/intraday/intraday.json` `exchange_time`, status "assumed"). The recorder report measures 7 candidates (`kotak/report.py` `calibrate`); `test_calibration_units_and_the_ist_as_utc_case` proves it can tell them apart |
| Mini touch-line `close_price` scaling (the doc says raw, the SDK divides) | PENDING KOTAK | `kotak/protocol.py:138` keeps `close_raw`. Not used by the default `scrips` mode. Runbook §3 |
| Auth reply 1119 counts as success (the SDK accepts it; the doc says "not by itself") | PENDING KOTAK | `kotak/feed.py:143` |
| The "never" sentinel (-2209008600, also as unsigned) becomes 0 | OFFLINE ONLY | `test_never_traded_timestamps_become_zero_…` |
| Pings: the WebSocket layer's ping (20 s interval, 20 s timeout) detects a dead connection | OFFLINE ONLY (arguments) / PENDING KOTAK (server answers pings) | `test_the_socket_asks_the_websocket_layer_for_pings` |
| Reconnect: re-authenticate, re-read dividers, re-send every subscription | OFFLINE ONLY | `test_a_drop_reconnects_reauthenticates_and_resubscribes_everything`; mutation (no resubscribe) caught |
| Auth failure stops without retry | OFFLINE ONLY | `test_auth_failure_stops_without_retry_…` |

### 3.3 Instrument master and subscriptions

| Claim | Status | Evidence |
|---|---|---|
| Header variants (BOM, spaces, trailing `;`, reordered and extra columns) | VERIFIED (parser) | `ScripMaster.test_bom_spaces_semicolons_…` |
| EQ series only; BE-only symbols reported; identical duplicate rows resolve; conflicting tokens are ambiguous | VERIFIED (parser) | `test_series_duplicates_and_empty_files`, `test_resolve_exact_ambiguous_and_missing` |
| An unreadable or changed scrip master is a message, not a traceback | VERIFIED | `test_an_unreadable_scrip_master_is_a_message_…`, `test_a_changed_file_resolves_from_the_file_given` |
| Kotak's real column names | PENDING KOTAK | `kotak/instruments.py:72` requires `pSymbol` and `pTrdSymbol` (SDK-read names); runbook §1 |
| ETFs are classified separately | NOT IMPLEMENTED | `test_etfs_are_not_classified` documents it: an EQ-series ETF resolves like a stock; `--top` can pick ETFs |
| Indices are context only: stored, never sent to the engine | VERIFIED | `Pipeline.test_index_candles_are_stored_but_never_reach_the_engine` |
| The 3,000-subscription limit | VERIFIED (client side) | `test_subscription_limit` |
| Every subscription acknowledged on every connection; refusals listed | OFFLINE ONLY | `Coverage.test_every_connection_must_have_every_subscription_acknowledged`, `test_an_acknowledgement_that_is_not_subscribed_is_listed` |
| Kotak's real acknowledgement key format | PENDING KOTAK | `kotak/report.py:170` matches on `keys` or `symbols`; runbook §1 |

### 3.4 Recorder completeness and reliability

| Claim | Status | Evidence |
|---|---|---|
| COMPLETE only when: the end marker exists, the stop time was reached and is at or after 15:30, every acknowledgement was received, no outage over 60 s, nothing missing, the journal undamaged, and the session over | VERIFIED | `Coverage.*`: 9 cases, including the killed-at-15:27 regression |
| Ctrl+C, a failure and the stop time each write a distinct end marker; a hard kill writes none | VERIFIED | `EndMarkerAndCredentials.test_the_stop_time_…`, `test_ctrl_c_…`, `test_a_failure_…`; mutation (no marker) caught |
| A network drop and reconnect are counted as down time; a crash and restart are never complete | VERIFIED | `test_short_reconnects_are_listed_long_ones_are_not_complete`, `test_a_crash_and_restart_is_never_complete_…` |
| A partial last line is reported and skipped | VERIFIED | `test_round_trip_and_a_partial_last_line`, `test_a_damaged_journal_is_not_complete` |
| Raw frames replay exactly | VERIFIED | Journal round-trip; `test_a_replay_is_deterministic` |
| Performance on a realistic full session | VERIFIED (synthetic load) | §4 |

### 3.5 The real-time data pipeline

| Claim | Status | Evidence |
|---|---|---|
| Duplicate, out-of-order, future, stale, malformed, crossed-book, out-of-band and unknown-instrument ticks are classified with reasons | VERIFIED | `test_intraday.Ticks.*` |
| The cumulative volume resets on a new session; repeated values never add volume | VERIFIED | R1, `test_duplicates_cannot_add_volume_…` |
| A volume reset within a session is rejected as out of order | VERIFIED (by design) | `test_duplicate_out_of_order_and_volume_regression`. A genuine intraday reset would stop that instrument's candles; real-data behaviour is PENDING KOTAK |
| A repeated cumulative volume with a new price is a book update, not a trade | VERIFIED (by design) | `test_trade_book_fresh_and_stale` |
| Candle boundaries from 09:15; 1m, 5m and 15m; the close cut at 15:30 | VERIFIED | `test_intraday.Candles.*` |
| Late ticks are never applied (per timeframe); missing intervals get no invented candle; special sessions without verified hours get no candles | VERIFIED | `test_late_ticks_…`, `test_missing_intervals_…`, `test_special_and_closed_days`, R10 |
| **An independent oracle rebuilds every candle exactly** (OHLC, trades, volume) | VERIFIED | `Pipeline.test_an_independent_oracle_rebuilds_every_candle_exactly`; `python -m india_quant.intraday oracle --date D` |
| **No strategy ever sees an open candle** (every CANDLE event is at or after its candle's end) | VERIFIED | `test_no_strategy_ever_sees_an_open_candle` |
| Rebuild determinism | VERIFIED | `test_the_same_ticks_make_the_same_candles`, `test_a_replay_is_deterministic` (ledger, normalized log and candles byte-equal) |
| **The live path and the replay path give the same ledger** | VERIFIED | `Pipeline.test_the_live_path_and_the_replay_path_give_the_same_ledger` (recorder with the runtime as sink, against a replay of the journal it wrote) |
| On real Kotak ticks | PENDING KOTAK | Runbook §2–3 |

### 3.6 Paper execution

| Claim | Status | Evidence |
|---|---|---|
| Market fills at the far side plus slippage; a missing book is modelled and labelled | VERIFIED | `Execution.test_market_fills_at_the_far_side_…` |
| A marketable limit fills capped; a resting limit fills only on a trade-through, at its price, for a share of what traded | VERIFIED | `test_a_marketable_limit_fills_capped_…` |
| Partial fills from displayed size; too little size fills nothing | VERIFIED | `test_thin_displayed_liquidity_…`; `test_engine.test_partial_fill`, `test_insufficient_liquidity_…` |
| A stale quote refuses new risk | VERIFIED | `test_a_stale_quote_refuses_new_risk`; demo criterion 10 |
| **An outage blocks new entries but keeps the stop; a gap through it fills at the worse price** | VERIFIED | `test_an_outage_keeps_the_stop_and_a_gap_through_it_…`, R11 |
| Stop, trailing stop, target, partial and time exits | VERIFIED | `test_partial_and_time_exits`; demo criterion 7; `test_engine_phase2.*` (stop, trailing, partial, gap) |
| Simultaneous stop and target | VERIFIED (daily bars) / not applicable (prints) | A single print cannot be at or below the stop and at or above the target; daily bars assume the stop: `test_engine_phase3.test_both_touched_assumes_the_stop` |
| Kill switch: cancels working entries, refuses new risk, lets exits through, recovers | VERIFIED | `test_kill_switch_cancels_entries_…`; `test_engine_phase2.test_the_kill_switch_blocks_entries_…` |
| Risk-limit rejections (quantity, order value); one signal never makes two orders; a duplicate event is refused | VERIFIED | `test_risk_limits_reject_and_a_signal_never_makes_two_orders` |
| Cash = capital − fills − costs; positions = fills | VERIFIED | Crash matrix invariants; demo criterion 8 |
| Queue position is **not** modelled (the fill model is a conservative participation share of displayed size or traded volume) | Stated limitation | `paper/matching.py` docstring; `config/paper/execution.json` |
| Unknown execution outcomes | Not applicable (paper) / NOT IMPLEMENTED (broker) | The paper broker is deterministic |

### 3.7 Crash and restart (12 injection points)

`python -m india_quant.intraday crashtest`, also `test_proof.CrashMatrix`. At each point the process dies (a `SystemExit` no layer catches), restarts on the same home, replays every journal and settles the session. Then all of the following are checked against an uninterrupted run:
- no duplicated signal, order or fill, and no order over-filled;
- positions match the fills, and cash matches capital less fills and costs;
- the hash chain is intact and reconciliation is clean;
- no completed candle is skipped or changed;
- the session is settled exactly once;
- a position without protection is never reported healthy;
- the signals are the same.

| Point | Result |
|---|---|
| After receiving a tick | PASS, identical to uninterrupted |
| After normalizing | PASS, identical |
| During candle construction | PASS, identical |
| After a candle is persisted | PASS, identical (FAILED before R8/R9) |
| After strategy evaluation | PASS, identical (FAILED before R8) |
| After signal recording | PASS, identical (FAILED before R8) |
| After order creation | PASS, identical (FAILED before R8) |
| After risk approval | PASS, identical (FAILED before R8) |
| During a partial fill | PASS, identical |
| After a fill, before the OMS publishes it | PASS, identical |
| During an exit | PASS, identical |
| During end-of-session settlement | PASS, identical; settled once |

One documented, legitimate difference exists in `python -m india_quant.intraday demo`, criterion 9. The process is killed *inside* the broker's handling of the print that would fill an entry. On resume, that print only marks and does not match, because the engine cannot know whether it matched before the kill. So the entry fills on the next print: 101.06 at 09:22:12 instead of 100.89 at 09:22:07. Nothing is duplicated, and the accounting reconciles.

### 3.8 Dry-run Kotak order adapter

| Claim | Status | Evidence |
|---|---|---|
| Place, modify and cancel requests use only documented paths and fields | VERIFIED (against the docs read 2026-11-14) | `test_place_request_matches_the_documented_fields`, `test_the_dry_run_router_sends_nothing`, R5 |
| Market intent becomes a protected limit, on the tick grid, never beyond the cap | VERIFIED | `test_market_intent_…`, R6 |
| An accepted response is never a fill; a timeout, 5xx or 429 is UNKNOWN | VERIFIED | `test_an_accepted_response_is_never_a_fill_…` |
| Unknown outcome: look up by tag before any resend; one submission per tag | VERIFIED | R7, `test_order_book_rows_statuses_and_unknown_order_recovery` |
| Stream updates are idempotent; a late fill after a cancel counts | VERIFIED (parser) | `test_stream_updates_are_idempotent_…` |
| Structurally unable to send: no network import, no send or connect call; nothing in the engine or runtime imports it | VERIFIED | `test_the_dry_run_module_has_no_network_code` (AST), `test_no_engine_or_intraday_module_imports_an_order_router` |
| Kotak accepts these requests; `ig` tag rules; the full `ordSt` list; 5xx semantics | PENDING BROKER | Runbook §5 |

### 3.9 Real broker integration

| Capability | Status |
|---|---|
| Sending real orders (place, modify, cancel) | NOT IMPLEMENTED (deliberately; live trading is locked) |
| Order-update WebSocket connection | NOT IMPLEMENTED (message parser only) |
| Broker order-status reconciliation | NOT IMPLEMENTED (order-book parser and `resolve_unknown` only) |
| Broker position reconciliation | NOT IMPLEMENTED over the network (`positions()` parser and `reconcile()` exist; carry-forward fields undocumented) |
| Holdings and funds reconciliation | NOT IMPLEMENTED (the funds endpoint is not verified in Kotak's docs) |
| Exchange-side protective stops | NOT IMPLEMENTED (`protective_stop()` builds a DAY SL-M request only) |
| **Overnight protection for CNC** | NOT AVAILABLE: Kotak's documented validity is DAY or IOC. **No real-money overnight position may be held** until Kotak confirms a multi-day stop (GTT/OCO), or the system flattens before the close |
| Stop modification after partial fills | NOT IMPLEMENTED at the broker (the paper exit manager resizes its stop) |
| Kill-switch cancellation at the broker | NOT IMPLEMENTED |
| Broker rejection handling | NOT IMPLEMENTED beyond `parse_ack` |
| Session expiry and re-authentication for orders | NOT IMPLEMENTED (the feed stops on auth failure; there is no order session) |
| Rate limits (10 per second) and order limits | NOT IMPLEMENTED in a sender (documented only) |

### 3.10 Strategy readiness

| Claim | Status | Evidence |
|---|---|---|
| Daily research strategies never run on intraday candles | VERIFIED | `test_the_loader_excludes_every_daily_strategy_…`; mutation caught |
| TEST strategies trade only TEST* instruments | VERIFIED | `test_a_test_strategy_cannot_trade_a_real_instrument_…` |
| Unapproved strategies are blocked at the activation gate | VERIFIED | Same test; demo criterion 4 |
| Timeframe compatibility and data-quality refusals | VERIFIED | `test_intraday.Strategies.*`; mutation (quality ignored) caught |
| Signals are reproducible and carry price and data quality; fills carry costs | VERIFIED | `test_every_fill_pays_costs_…`, `test_a_replay_is_deterministic` |
| No look-ahead; no open candle used | VERIFIED | `test_no_strategy_ever_sees_an_open_candle` |
| Replay and forward (live) use the same logic | VERIFIED | `test_the_live_path_and_the_replay_path_…` |
| **A genuine, NSE-tradable, validated intraday strategy** | NOT IMPLEMENTED | None exists. Needed: an intraday historical dataset (the recorder's sessions), an intraday research protocol with the same gates as the daily one (costs, out-of-sample, PBO), a holdout, pre-registration, then paper evidence. **No profitability is claimed from synthetic fixtures.** |

## 4. Full-session performance (synthetic, realistic load)

**Generator:** `india_quant.intraday.fixtures.write_full_session` builds a deterministic full session: 50 instruments, one touch-line update a second each, 09:00–15:40, batched 10 packets to a frame. Commands: `python -m india_quant.intraday perf`, or the individual measurements below.

| Measurement | Result |
|---|---|
| Journal | 287.9 MB for 1,200,000 packets in 120,000 frames |
| Recorder report on the full session | **76–87 s**; peak process memory **170 MB** (147 MB above baseline, about 0.5× the journal; psutil `peak_wset`); 1,200,000 ticks; coverage **COMPLETE**; timestamp verdict **seconds** (correct for the fixture) |
| Runtime throughput (09:00–09:25, 50 instruments: 75,000 ticks, 15,000 quote events, 500 candle events) | 1,500 market seconds in **137 s of wall time: 10.9× faster than real time**, health OK. Measured while another heavy process ran, so conservative |
| Ledger growth | 46,503 records in 25 minutes (18.9 MB). A full day is about **744,000 records, about 300 MB** |
| Restart state rebuild from the ledger | 2.3 s for 46,503 events; about **37 s** for a full day (linear estimate) |

**Limitations these numbers expose (not defects, but they need attention before long live runs):**
- **Ledger size:** every forwarded quote is three ledger records, so a full day's ledger is about 300 MB and a late-day restart takes about 37 s plus the journal replay. Thinning quote records for instruments with no position or order (they only keep the feed-alive check) would cut this; this is deferred deliberately, because it changes what a restart can prove.
- **Tick rate:** a real touch line may update faster than once a second. The 10.9× margin was measured at one update a second per instrument. Quotes to the engine are throttled (all for held or working instruments, else one per 5 s), so a higher raw tick rate mainly adds validation and candle work. The headroom at real Kotak rates is unmeasured (PENDING KOTAK: the first recording's `report` and a `replay` of it give the numbers).

## 5. Daily-engine compatibility

- **Byte-for-byte record check:** the committed version (`02ebc9f`, exported with `git archive`, read-only) and the working tree each ran the daily engine's deterministic demonstrations (`python -m india_quant.engine demo` and `demo3`).
- **Result:** across 26 ledgers and **1,313 records, sequence, kind and payload are identical** (the process id excluded). The only differences are the timestamps of the 40 `engine_started` / `engine_recovery` records, which the demonstration stamps with the time it is run.
- **Test check:** `test_intraday.EngineAdditions.test_daily_records_are_unchanged` checks the same at the record level.
- **Production engine:** pid 33000 was never touched. Its ledger (18 events) verifies before and after (`python -m india_quant.engine verify`).

## 6. Readiness

### Final regression (after the last code change)

| Check | Result |
|---|---|
| Full suite (`python -m pytest -p no:cacheprovider`) | **857 passed** (8 min 46 s). This includes the recorder (66), intraday (38), proof (35) and all daily-engine tests |
| Mutation checks on the final code | **19 of 19 caught**:<br>• recorder (6): field width, divider, resubscribe, scrub, mask, end marker;<br>• intraday (6): duplicates, late ticks, volume, data quality, book, daily strategy on candles;<br>• this campaign's fixes (7): R1, R3, R4, R6, R7, R8, R9. |
| `git diff --check` | Clean; no CRLF in any changed file |
| Credentials, personal information, local paths in the 35 changed files | None found (pattern scan; the test-fixture secrets are labelled `SECRET-…`) |
| Daily-engine records | Identical in sequence, kind and payload across 1,313 records (§5) |
| Daily engine pid 33000 | Running, untouched; ledger 18 events, `verify` clean |
| Strategy approvals | None approved, `paper_enabled` = [] (unchanged) |
| Live trading | `LIVE_TRADING_ENABLED = False` (unchanged) |
| Git | Nothing staged, committed or pushed |

### Readiness summary

**Genuinely proven (offline, but independent of Kotak's behaviour):**
- **Pipeline logic:** tick classification, candle construction (checked by an independent oracle), no look-ahead, and the same logic on the live and replay paths.
- **Paper execution:** fills, partial fills, stale-data refusal, stops and gaps, kill switch, risk limits, duplicate prevention, and accounting.
- **Crash safety:** 12 kill points, each restarting identical to an uninterrupted run.
- **Recorder:** credential hygiene, completion logic, and full-session performance on synthetic load.
- **Dry-run adapter:** cannot send, by its structure.
- **Daily engine:** records unchanged.

**Proven only offline, against Kotak's documentation:**
- packet layouts, dividers, the login request shape, reconnect and resubscription, acknowledgement handling, the scrip-master parser, and the order request and response formats.

**Needs a real Kotak session** (runbook §1–3):
- that the login works, and whether `feedUrl` is returned;
- the scrip-master columns, and the acknowledgement key format;
- the exchange-timestamp unit and epoch (assumed seconds);
- the mini-touch `close_price` scaling, and whether 1119 means success;
- whether the server answers pings, and decode results on real packets;
- whether the touch line is sampled, and tick rates and runtime headroom;
- candle agreement with the NSE bhavcopy.

**Needs Kotak's written confirmation** (runbook §5):
- session lifetime and TOTP automation;
- `ig` tag rules, the `ordSt` list, and 5xx semantics;
- GTT or multi-day stops;
- connection limits, algo registration and hosting rules.

**Not implemented:**
- all real broker order handling: sending, the order-update stream connection, broker reconciliation, broker-side stops, broker kill-switch cancellation, rejection handling, the order session, and rate limiting;
- ETF classification (since implemented: see the completion pass at the top of this report);
- ledger thinning for long sessions;
- **any genuine, validated NSE intraday strategy.**

**Is any real-money trading permitted?** **No.**
- Live trading is locked in code.
- No strategy is approved.
- No order path to Kotak exists.
- Kotak's stops are documented as DAY or IOC only, so an overnight CNC position would have no broker-side protection.

The next defensible step is the weekend pre-flight, then one controlled trading session, following `docs/KOTAK_LIVE_SESSION_RUNBOOK.md`. Both are recording and paper only.
