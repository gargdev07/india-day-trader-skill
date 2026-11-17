# Session report: Tuesday 17 November 2026 (NSE paper session)

**Verdict: NOT SUCCESSFUL as a live session.** The market data was recorded completely, but both paper books stopped
during the day, the supervisor died unnoticed, and no intraday strategy could produce a trade, because of a sector
defect. Every figure for hypothetical trades below comes from a **replay of the recorded journal with corrected code**,
run after the close. It is not live paper trading.

Paper only. No order went to Kotak. No strategy is approved.

Evidence: `../ops/evidence-2026-11-17/`

| File | Contents |
|---|---|
| `*_as_run.*` | the reports, recount and freeze check from the code that actually ran today |
| `*_replay_fixed.*` | the reports and recount after the fixes and the replay |

## 1. Timeline (IST)

| Time | Event |
|---|---|
| 02:50 to 08:55 | The PC was in standby (Kernel-Power 506/507). The 08:45 start was missed. |
| 08:57 | Supervisor, dashboard, news service and both intraday books started. |
| 09:00 | Kotak login. The recorder connected with 12 subscriptions. |
| 09:01 | Supervisor state READY. |
| 09:02:26 | **Main paper book stopped**: `PermissionError [WinError 5]` replacing `paper_intraday/telemetry.json`. The recorder in the same process kept recording. |
| about 09:57 | **Supervisor process gone**: its last status write was at 09:57:45. Its console output is not preserved, so the cause is not proven; the same error writing `ops/status.json` is likely. |
| 10:30:50 | **Shadow book crashed**: the same `PermissionError` on `paper_intraday_shadow/telemetry.json`. Nothing restarted it, because the supervisor was gone. |
| 11:24 | A fresh shadow book (`paper_intraday_shadow_r2`) was started by hand with the user's approval. It caught up from the journal and then followed live until 15:40. |
| 15:15 | **NSE closing auction session** began (live since 3 Aug 2026, 15:15 to 15:35). Stock quotes became crossed (indicative) and no stock traded continuously after this. |
| 15:40 | All services ended at their `--until` time. |

## 2. Market data (Kotak WebSocket recorder)

The recorder ran 09:00:39 to 15:40:01.

- **Connection:** never dropped (**0 reconnects**). It received 57,929 frames carrying 346,767 ticks.
- **Validator:** 332,825 ticks accepted. 11,226 were malformed (crossed books: pre-open 09:00 to 09:08 and the closing auction after 15:15), plus 1,972 duplicates, 49 stale and 7 out of order.
- **Delay:** sampled every 30 minutes, the exchange-to-receipt delay was 0.2 to 1.2 s. Kotak timestamps are whole seconds, and the PC clock's sync was not verified. Kotak sends about 1 update per second per instrument (snapshots), not every trade.
- **Candles:** 0 late.

## 3. Intraday strategies (7 versions, 10 stocks, every 5-minute candle)

**Evaluation frequency:**
- Each strategy has 730 evaluation records: 73 candles × 10 stocks, with **0 missed**. The 15:15 and 15:20 slots have no candle, because no stock traded in the auction: 20 slots in total, which the report shows as feed gaps.
- Live (crashed book, then `_r2`) and replay agree on every record except 21 on the 15:10 candle. There, freshness depended on timing against the 15:15 auction start (14 + 7 "no fresh quote" swaps), and none was a signal.
- The 63 skipped records on the 15:25 candle are auction-period candles with no fresh quote.

**Signals:** 24 in total, identical live and in the replay. Every one was ALLOWED by the news gate, which knew of 1,405 news events and refused none.

| Strategy | Version | Signals | Entries | Exits | Risk rejections | Net P&L Rs (after costs) | Costs Rs |
|---|---|---|---|---|---|---|---|
| intraday_orb | runtime | 9 | 2 | 2 | 7 | -70.97 | 41.67 |
| orb_15m | 1 | 9 | 1 | 1 | 8 | -110.60 | 20.60 |
| vwap_reclaim | 1 | 3 | 1 | 1 | 2 | +87.66 | 17.74 |
| intraday_orb_volume | runtime | 2 | 1 | 1 | 1 | +167.46 | 20.14 |
| intraday_mean_reversion | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| gap_and_go | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| intraday_vwap_reclaim | runtime | 0 | 0 | 0 | 0 | 0 | 0 |
| **Book** | | **24** | **5** | **5** | **19** | **+73.56** (equity Rs 100,073.56) | **100.15** |

The "risk rejections" column counts orders refused by the risk checks.

**Hypothetical trades (final replay with every fix, `paper_intraday_shadow_replay2`):**

| Stock | Strategy | Entry | Exit | Qty | Exit reason | Net Rs |
|---|---|---|---|---|---|---|
| SBIN | intraday_orb | 09:40 @ 1101.97 | 15:10 | 18 | time exit 15:10 | +92.85 |
| TCS | intraday_orb | 09:45 @ 2423.11 | 15:10 | 8 | time exit 15:10 | -163.81 |
| LT | vwap_reclaim | 10:15 @ 4156.45 | 11:05 @ 4182.80 | 4 | target 4184.90 | +87.66 |
| RELIANCE | intraday_orb_volume | 11:10 @ 1345.20 | 13:31 @ 1358.60 | 14 | target 1359.50 | +167.46 |
| BHARTIARTL | orb_15m | 11:40 @ 2159.90 | 15:10 @ 2149.90 | 9 | time limit 12,600 s | -110.60 |

Every exit came from the strategy's own rules (a target, or the time exit at 15:10). The broker's backstop square-off
was not needed, and no position was ever left without a working stop. A first replay, before fixes 8 to 10, had closed
SBIN and TCS in the 15:15 closing auction at unrealistic prices, for +91.94 in total. This replay supersedes it.

**Risk decisions:** 19 entry orders were rejected, every rejection a genuine limit (the counts below are from the first replay, which also included 2 exit orders misread as entries at 15:15; fix 9). Most came from two strategies (orb_15m and
intraday_orb) signalling on the same stock at the same candle, which doubled the exposure:

| Check that refused the order | Orders |
|---|---|
| Strategy exposure over 40% of capital (intraday_orb) | 6 |
| Single position over 20% of capital (one also over the strategy limit) | 6 |
| Financial Services sector over 30% | 5 |
| No new entries after 15:15 | 2 |
| Information Technology sector over 30% | 1 |
| Total exposure over 80% | 1 |

Reconciliation is clean, every position was protected by a stop, and the book ended flat.

**One day of data proves nothing about profitability.** All of these strategies remain unapproved.

## 4. Daily (25) and F&O (18) strategies

Not evaluated yet, which is correct for their cycle. The daily engine evaluates 17 November after NSE publishes its
end-of-day data (the nightly run at about 21:30), and the F&O forward tracker runs the same night.

The daily engine (pid 24264) still runs the **old loader**: 17 keys; the 8 newer versions are skipped, and 7 names are
labelled with the wrong version. The prepared restart (`docs/DAILY_ENGINE_RESTART_PROCEDURE.md`) has **not** been
approved or run.

## 5. Defects found today and fixed after the close (uncommitted)

1. **File-lock crash (Windows).** `os.replace` fails while another process has the target open.
   - `data/atomic.py` now retries for about 2.5 s.
   - `IntradayRuntime.write_telemetry` skips and counts a telemetry write that still fails, instead of stopping the book.
2. **No sector for real stocks.** The intraday books only got sectors from the test strategy's config, so the broker
   refused every real entry (`missing input: sector_after`): live, 24 signals gave 0 fills.
   - The books now load the NSE Nifty 500 industry list, the daily engine's own source (`intraday.runtime.nse_sectors`).
   - This is used for live, replay, shadow and session-report.
   - The fixture never showed the bug because its test strategy assigns a "TEST" sector.
3. **Supervisor died silently.** A failing iteration is now logged as an event and the loop continues.
4. **Evaluation total overcounted** (140 shown for 70): it now counts only the strategies that trade the instrument.
5. **Square-off fills not attributed** to their strategy in the report, which showed "a position is still open". Fixed
   via `order_accepted`.
6. **Realized P&L shown before costs.** The dashboard's Day P&L now subtracts costs. The recount compares gross with
   gross and net with net.

Tests: `tests/test_session_fixes_2026_11_17.py`, 10 tests:
- a reader holding the file open during a write;
- retries, then raises;
- the industry list is loaded into the book;
- the 10 real stocks have sectors;
- fills happen;
- the evaluation total;
- a telemetry failure is not fatal;
- the supervisor survives a failing iteration.

7. **Dashboard refused POSTs without reading the body.** Windows then reset the connection, so the client saw
   "connection aborted" instead of 403 (the existing test failed 2 runs in 3). The body is now read (up to 64 KB)
   before any answer; the test passed 5 runs in 5.

8. **intraday_orb had no intraday exit.** Its signals carried no exit spec, so the engine applied its swing default
   (a 5% stop, 20 sessions, no time exit), and only the broker's 15:15 square-off closed its positions, inside the
   closing auction. It now has a stop at the range low and a time exit at 15:10.
9. **At the square-off, re-placed stops were refused as "no new entries"** and raised a false "unprotected" alert. The
   broker's backstop square-off now runs at 15:12, inside continuous trading, and the refusal says the position is
   already being closed.
10. **Closing auction unknown to the supervisor.** After 15:15 it would have alarmed on "stale" stock prices. It now has
    a `closing_auction` phase (15:15 to 15:35), and the dashboard shows the real session times.
11. **Supervisor output lost.** It now logs to `ops/logs/supervisor-YYYYMMDD.log`, including any crash.
12. **A mistake of mine, found by the new CLI test before it reached a session:** a local import broke every `ops` command.

13. **A stopped main book was never recovered.** When the recorder switches its paper runtime off, the supervisor now
    starts the main book as a separate journal follower (`python -m india_quant.intraday follow`). The follower catches
    up into the same ledger: events already there are refused, so nothing is duplicated. It then follows the live feed.
    - It refuses to start while the live runtime is healthy, and the supervisor stops it if the live process restarts
      with its own book: one writer per ledger.
    - The dead runtime no longer writes its final telemetry over the follower's.
    - **Proof on today's real data:** a copy of today's crashed main book (stopped at 09:02) was recovered by the
      follower through 15:40. Its 3 strategies have 730 records each, with 0 missed. Its 11 signals were all refused
      by the activation gate, which is correct because nothing is approved. Reconciliation is clean.
    - Folder: `../paper_intraday_recovery_proof`.

## 5b. Evening inspection (19:45 to 21:15 IST): every part checked again, and what it found

- **F&O forward tracker (18 versions):**
  - Every version was evaluated nightly through 16 Nov, with no errors. The futures prices were checked against NSE's
    bhavcopy: for example, NIFTY futures opened at 23,524.70 on 3 Nov and closed at 24,588 on 5 Nov, so those trades
    were genuinely stopped out.
  - **Finding:** every F&O trade is 1 lot (NIFTY about Rs 16.6 lakh notional), but its rupee result sat next to the
    Rs 1,00,000 paper capital. **Fixed:** each F&O row now says the rupees are per lot and the R multiples are what
    counts. The options rows also say their fills are not audited.
- **Daily shadow (25 versions):**
  - 17 strategies evaluated 16 Nov without errors.
  - The 8 cross-sectional strategies have never signalled. That is correct by their rule: they rebalance on the first
    session of each month only when the Nifty 50 is above its 200-day average. On 2 Nov the Nifty was 23,441 against
    an average of 24,022, so they bought nothing. The next rebalance is 1 Dec.
- **Defect, a mistake of mine:** the 19:10 daily engine restart got `--data-root ..qdata` (Bash dropped a backslash).
  The engine ran "healthy" for 1.5 h without seeing any data, and would have skipped tonight's session.
  - **Fixed:** it was restarted at 20:50 with the absolute path (pid 36176). It saw the 16 Nov watermark at once.
  - **Prevented:** `engine run/start --forward` now refuses a data root with no `processed/manifest.json`.
- **Defect:** gap_and_go silently took the most recent close in the data as "yesterday". If the nightly run failed,
  every gap would have been measured from the wrong day.
  - **Fixed:** it now uses only the previous NSE session's close; otherwise it gets no closes, and every evaluation
    record says "no previous close".
- **Session simulation** (`ops simulate`): all 11 criteria pass on the new code.
- **Standby cause (Windows event log):**
  - 01:36 "Lid", 02:11 "AC/DC Display Burst Suppressed", 02:50 "Battery Drain Budget Exceeded".
  - Idle sleep is already off on both mains and battery. The PC slept because the lid was closed and it was on battery.
  - **The lid must stay open with the charger in**, or the lid action must be set to "Do nothing" (a system setting
    for the user).

## 5c. Tonight's nightly run, verified (21:30 to 21:42 IST)

- **Data:** run `20261117T160005Z-2284`, status OK, no warnings or errors. Cash, futures, options and both indices
  through 17 Nov.
- **F&O (18 versions):** every version was evaluated for 17 Nov with no errors. Four trades closed on 17 Nov (the
  weekly NIFTY expiry):
  - fut_weekly_momentum: BANKNIFTY +0.52R, NIFTY -0.03R;
  - opt_expiry_day_condor: +0.04R;
  - opt_expiry_straddle: +0.13R.
- **Daily shadow (25 versions):** the engine evaluated 17 Nov at 21:40 with **all 25 strategy keys** (the 8 newer
  versions for the first time).
  - The 8 cross-sectional versions are correctly idle until the 1 Dec rebalance.
  - Each version 2 has the same signal count as its version 1, because the extra Rs 50 price filter does not bind on
    Nifty 500 stocks. They are separate books.
  - Totals: 672 open hypothetical positions and 370 pending entries.
- **For 18 Nov:** gap_and_go has the 17 Nov closes (2,760 stocks), 18 Nov is a normal session, and the code freeze is
  unchanged (`37ffc8a4ca48f25b`).

**Test results (final code):** the full suite passed, **1,098 of 1,098**, including 22 new tests in
`tests/test_session_fixes_2026_11_17.py`.

**Code freeze:**
- The freeze used during today's session was `a74f8a62f99d24a4`.
- Intermediate freezes: `bfb16ac6963128c3` and `94d7967965e0c0d0`.
- Final freeze: **`37ffc8a4ca48f25b`** (145 files), written at 21:16 IST; `073dcec4c7f2d748` was the one before it. Earlier manifests are kept in the evidence folder.
- The dashboard runs the final code (pid 36232).

**Daily engine restarted at 19:10 IST** (approved by the user), **then again at 20:50**, because the 19:10 start had a
broken data path (see 5b). It now runs as pid 36176 with `--data-root C:\Users\gargd\trading_skill_claude\qdata`.
The 19:10 restart:
- The pre-check passed all 6 checks; the backup is in `backups/paper_engine-20261117T191032`.
- Graceful stop of pid 24264, then start: pid 20084.
- Recovery: no actions, no problems.
- Both ledger chains are intact: 24 ≥ 21 events and 10,406 = 10,406.
- The scheduled task is unchanged (SHA-256 `B9E3D47E…6E6515`); its next run is 21:30.
- The new loader holds 25 strategy keys. The 25 keys in `shadow/reports/latest.json` are confirmed after tonight's run.

## 6. Open items

- **NSE auction change.** Secondary sources report the auction moving to 15:30 to 15:40 from 7 Dec 2026. Not verified
  at the primary source; `CONTINUOUS_END` and the 15:12 backstop must be revisited then.
- **Main book for today:** recovered in `../paper_intraday_recovery_proof` (see fix 13), not in the live folder, which
  stays as it was left at 09:02, as evidence.
- **Not yet proven live:** every fix is proven on today's recorded data and by the tests; 18 Nov is their first live
  session.
- **Recount mismatch left:** the main book's crashed telemetry still shows 2 orders from 16 Nov. That counter belongs to
  a dead process and will not change.
- **PC standby.** The PC slept from 02:50 to 08:55. Power settings are system settings, so they are left to the user.
- Nothing has been committed or pushed.
