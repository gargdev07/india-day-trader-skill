# Running INDIA QUANT on your own (handover, 20 Nov 2026)

Everything below runs **paper only**. No code in this repository can send an order to Kotak or any broker:
`india_quant.safety.LIVE_TRADING_ENABLED = False`, and there is no order router. Do not change that until a strategy
has earned it (fix plan Phase 9, B22) and you have decided in writing.

## 1. What runs by itself

Four Windows scheduled tasks (installed by `scripts\install_scheduled_tasks.ps1`). Each one wakes the PC, and starts
late if the PC was off at its time.

| Time | Task | What it does |
| --- | --- | --- |
| 08:45 | INDIA QUANT session | `scripts\start_trading_day.ps1`: the supervisor (`python -m india_quant.ops session`). It logs in to Kotak with the stored login, records the live feed, runs the main and shadow paper books, news, the daily engine and (from 20 Nov) the NIFTY / BANKNIFTY option-chain recorder, until 15:40. It stops by itself on an NSE holiday. |
| 21:30 | INDIA QUANT daily forward run | `python -m india_quant.live daily`: NSE's official end-of-day data into `..\qdata`. |
| 19:30 | INDIA QUANT SPAN margins | NSE's SPAN file and the exchange margin of the F&O structures: `research\SPAN_MARGINS.md`. |
| 22:30 | INDIA QUANT Kotak nightly | Kotak 5-minute history for the liquid 100 and its check against the NSE bhavcopy. |

You need to do nothing on a normal day. Keep the PC plugged in, with the lid setting you chose (lid closed = do
nothing).

Check the tasks are there:

```powershell
Get-ScheduledTask -TaskName "INDIA QUANT*" | Get-ScheduledTaskInfo | Format-Table TaskName, LastRunTime, LastTaskResult, NextRunTime
```

## 2. How you hear about a problem

A Windows notification (and `..\ops\alerts.jsonl`) when, during market hours, a book stops evaluating, the Kotak
feed is silent for over a minute, the disk is over 80 % full, or the nightly data run did not happen. Each alert
fires once per condition, after 60 seconds.

To get alerts on your phone, install the ntfy app, subscribe to a topic name only you know, and put it in
`config\ops\alerts.json`: `{"toast": true, "ntfy_topic": "your-secret-topic"}`. Test with:

```powershell
python -m india_quant.ops alert-drill
```

## 3. Looking at a day

| Command (run in `india-day-trader-skill`) | Shows |
| --- | --- |
| `python -m india_quant.ops status` | The supervisor's checks right now: READY, DEGRADED or WAITING_FOR_LOGIN, and why. |
| `python -m india_quant.ops dashboard` | The same in a browser, at http://127.0.0.1:8765. |
| `python -m india_quant.ops report --date 2026-11-20` | The evening report: every strategy, its signals, orders and fills; `..\ops\reports\`. |
| `python -m india_quant.ops parity --date 2026-11-20` | Live candles against the research data: are the books trading what research tested? |
| `python -m india_quant.ops verify --date 2026-11-20` | The day's acceptance checks after the close. |
| `python -m india_quant.broker.kotak chain-report --date 2026-11-20` | The option-chain recording: no gap above 10 minutes. |
| `python -m india_quant.research.mom2_forward` | Momentum v2's forward paper test, through the newest qdata session: `research\MOMENTUM_V2_FORWARD.md`. Run it after each month's first trading day. |

## 4. When something breaks

| You see | Do this |
| --- | --- |
| WAITING_FOR_LOGIN all morning | The stored login stopped working (Kotak changed the access token, or your MPIN / TOTP changed). In a terminal: `python -m india_quant.broker.kotak autologin-test`. If it fails: `python -m india_quant.broker.kotak autologin-setup` and type each item at the hidden prompts (the TOTP item is the **secret key** from Kotak's TOTP registration, not a 6-digit code). Then restart the day: `powershell -ExecutionPolicy Bypass -File scripts\start_trading_day.ps1`. |
| "book stopped" alert | `python -m india_quant.ops status`. The supervisor restarts a dead book up to 5 times and the book catches up from the recording, so a short gap loses nothing. If it says "gave up", rerun `scripts\start_trading_day.ps1`. |
| "nightly data run has not happened" | Run it by hand: `python -m india_quant.live daily --root ..\qdata`. |
| Disk alert | The project uses about 7 GB of its own. The replay folders `..\paper_intraday_shadow_replay*` and `..\paper_intraday_recovery_proof` (about 1 GB together) are old proofs you may archive elsewhere. Do not delete `..\qdata`, `..\market_history`, `..\market_feed` or any `ledger.sqlite`. |
| A session ran on old code | `python -m india_quant.ops freeze --check` tells you if the code changed since the freeze. After you change code on purpose: run the tests, then `python -m india_quant.ops freeze`. |

Never change code while a session is running (09:00-15:40). Change it after the close, run the tests, freeze.

## 5. Tests

```powershell
python -m pytest -q
```

1,200+ tests; about 20 minutes on an idle PC, longer during a session. All must pass before a change is used.

## 6. The decisions that are yours

- **Momentum v2** (`research\MOMENTUM_V2_RESULTS.md`): `mom2_plain`, `mom2_lowvol` and `mom2_high52` passed
  development, validation and the holdout, and are SUSPENDED until a forward paper test and your decision. They
  rebalance on the first trading day of each month (next: 1 Dec 2026). Look at the forward file after at least 3 to 6
  rebalances. Moving one into the main paper book is a status change (`SUSPENDED -> PAPER_ACTIVE` in
  `research\strategy_status.json` through `india_quant.strategy.registry.set_status`), made between sessions, with the
  reason and the forward record as evidence.
- **Everything else** that was tested is REJECTED or research only (`docs\WHERE_STRATEGIES_RUN.md`). A REJECTED
  strategy comes back only as a new version with new rules and a new pre-registration: never re-run a failed test
  hoping for a different answer.
- **Real money** (fix plan Phase 9, B22): only after a strategy passes the holdout **and** 3 or more months of forward
  paper trading whose fills match research (parity). Then: static IP registered with Kotak, an order path with
  protected limit orders only, a tiny size (e.g. Rs 10,000) with a hard daily loss limit, and the
  `LIVE_TRADING_ENABLED` lock changed only by your written decision. This is a description of the plan, not
  investment advice.

## 7. What cannot be done from here

- **B16**: needs you in Kotak's web tool.
- **B18** (a cloud server, so the PC need not be on): a paid server and its setup.
- Time: a month of nightly Kotak data checks, and the forward months of momentum v2.

## 8. Removing it all

```powershell
Unregister-ScheduledTask -TaskName "INDIA QUANT*" -Confirm:$false
```

```powershell
python -m india_quant.broker.kotak autologin-remove
```
