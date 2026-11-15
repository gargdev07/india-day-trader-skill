# Kotak live session runbook

This runbook covers the first authenticated sessions: the closed-market preflight (Sunday 15 November 2026), then one controlled NSE trading session (Monday 16 November 2026). It validates live market data and runs the **paper** pipeline on it.

**No order is ever sent to Kotak.** The repository has no code that could send one: the order adapter is dry-run only, and live trading is locked in code (docs/BROKER_SAFETY_SPEC.md). The daily engine (`../paper_engine`, pid 33000), its ledger, `qdata` and the 21:30 task are not touched by anything below.

You type every credential at a hidden prompt in your own terminal: the access token, mobile, UCC, TOTP and MPIN. Never paste them into a chat, a file, a command line or an environment variable. The commands read them with `getpass` and nothing else.

## 0. Before either session

1. **Kotak Neo Trade API access.** Get an access token from NEO → More → TradeAPI → API Dashboard, and register TOTP there. Market data needs no static IP; Kotak checks the IP only on order APIs.
2. **The PC clock.** It must be correct to within 1 s. Tick validation rejects a tick timestamped more than 2 s after it was received (`config/intraday/intraday.json` `future_tolerance_seconds`), so a fast PC clock would reject the whole feed.
   ```bash
   w32tm /query /status
   ```
   If the offset is over 0.5 s, resync (Settings → Time → Sync now).
3. **Power.** The PC must not sleep during the session: plug in, and set sleep to "Never" for the day.
4. **Offline proofs.** Run them first; each must report ALL PASS:
   ```bash
   python -m india_quant.intraday demo
   ```
   ```bash
   python -m india_quant.intraday crashtest
   ```

## 1. Closed-market preflight (today, Sunday 15 November)

```bash
python -m india_quant.broker.kotak preflight --symbols RELIANCE,TCS --index "Nifty 50"
```

It asks for the five credentials at hidden prompts. Type the TOTP last, within its 30 s. It then:
- downloads and parses today's scrip master;
- resolves and **classifies** the symbols against NSE's own listings (`qdata`, read only);
- opens the market-data socket, authenticates, subscribes and waits for the acknowledgements;
- **closes the socket on purpose**, then checks that the client reconnects, re-authenticates and resubscribes, and that Kotak acknowledges again.

Its journal goes to `../market_feed/kotak/preflight/<date>/`, never into a day's recording. At the end it scans everything it wrote for the session's secrets.

| Check | PASS means | If it fails |
|---|---|---|
| 1 login | The two-step login returned a session | `login refused: …`: a TOTP older than 30 s, a wrong MPIN, or an expired access token |
| 2 session parsed | base URL and feed URL present; session valid | Note what is missing (your secrets are already blanked) |
| 3 feed URL | A `wss://` URL **from the login response** | NOT OBSERVED: the login gave no feedUrl, so the documented default is assumed (question 8) |
| 4 scrip master | The CSV downloaded and parsed; row count and columns listed | `no pSymbol column`: send the column list; record with `--tokens nse_cm|<token>` meanwhile |
| 5 unique tokens | Every symbol resolved to exactly one token; no token shared | The unresolved or duplicated symbols are named |
| 6 socket connected | A `connected` status | The status sequence is shown |
| 7 socket authenticated | An auth reply (1117/1119) with dividers | `auth_failed` with Kotak's message, secrets blanked |
| 8 subscriptions accepted | Every key sent; no `subscribe_refused` | The refusal is shown |
| 9 acknowledgements parsed | Every key acknowledged (1109) | The unacknowledged keys: note the key format Kotak used (an index may acknowledge under its name) |
| 10 disconnect and reconnect | After the forced close: disconnected → connected again | The statuses after the drop |
| 11 resubscription | Every key re-sent and re-acknowledged on the new connection | Counts sent / acknowledged |
| 12 secrets redacted | No access token, session token or sid in the journal, meta, universe or report | The file is named. Delete it, and report the defect. A 6-digit TOTP and the MPIN are too short to tell from data, so they are listed as not scannable |

`PREFLIGHT PASSED: all 12 checks` is the pass. **A closed market proves login, subscription and reconnection only.** The report always says market data is NOT VALIDATED, whatever frames arrived.

Send me the printed checklist; it contains no secret. The JSON report is at the path it prints.

## 2. The Monday paper session (16 November)

**Scope:**
- 10 liquid, classified NSE equities and two indices;
- the touch line (`scrips` mode);
- the paper pipeline, telemetry, and an end-of-day verdict.

### 2.1 Start (08:50–08:58 IST)

**First, start the news service in its own terminal** (it needs no login; it reads public RSS only):

```bash
python -m india_quant.news run --until 15:40
```

- The runtime's news gate reads `../news_store`. If the news service is not running, the mandatory source (`nse_announcements`) goes stale after 15 minutes. Telemetry then shows `news.mandatory_source_problems`, health turns `degraded`, and **every new paper entry is refused**. Exits are never affected.
- `python -m india_quant.news status` shows each source's health and the active severe events. `python -m india_quant.news verify` checks the store's hash chain.
- `INDIA_QUANT_NO_NEWS=1` runs the runtime without the gate. Use it only for a deliberate comparison, and record that you did.

**Then, in a second terminal**, log in and start the paper runtime:

```bash
python -m india_quant.intraday live --symbols RELIANCE,HDFCBANK,ICICIBANK,INFY,TCS,SBIN,BHARTIARTL,ITC,LT,AXISBANK --index "Nifty 50,Nifty Bank" --until 15:40
```

- The universe is printed before recording starts: `universe: 10 requested, 10 resolved, 10 eligible …`. Every excluded symbol is listed with its reason (ETF, unknown, unresolved, duplicate token). The classification is written to `../market_feed/kotak/<date>/universe-<time>.json` and into each journal's meta.
- Do not use `--top` without reading the printed skip list. `--top` already drops ETFs such as LIQUIDBEES, GOLDBEES and SILVERBEES.
- The run records into `../market_feed/kotak/<date>/` and paper-trades into `../paper_intraday/`.

What to expect from the strategies:
- Only the TEST strategy may place paper orders, and only on TEST* instruments, so **no paper order is expected on real names**.
- The research candidates (`intraday_orb`, `intraday_orb_volume`, `intraday_vwap_reclaim`) evaluate every completed 5-minute candle of the eligible equities. Their signals are recorded, and the activation gate rejects every order they ask for (`paper.activation_rejections` counts them). That is expected: none is approved.

### 2.2 Watch (every 30–60 minutes)

```bash
python -m india_quant.intraday telemetry
```

| Field | Healthy | Act when |
|---|---|---|
| `health.status` | `ok` | `degraded`: read `health.reasons` |
| `feed.state` | `subscribed` | `disconnected` for more than a minute, or `auth_failed` |
| `subscriptions.instruments.<key>.status` | `live` | `not acknowledged` (after 30 s), `acknowledged, no tick`, `silent N s`, or `acknowledged, rejected ticks only` |
| `subscriptions.missing_or_silent` | `[]` | Any liquid name listed for more than a few minutes |
| `ticks.per_instrument.<SYM>.lag_seconds` | Under 2 | Over 10 (stale), or negative beyond -2 (clock skew) |
| `ticks.validator` | Mostly `accepted` | Many `from the future` (PC clock), `out of order`, or `no exchange time` |
| `candles.last.1m.<SYM>.age_seconds` | Under 120 | A liquid name with a minute candle older than 5 minutes |
| `paper.unprotected_positions`, `paper.positions_without_fresh_quote` | `[]` | Anything listed: health is degraded by design |
| `paper.reconciliation.clean` | `true` | Anything else: stop, and keep every file |
| `universe.not_tradable` | The indices, and any excluded symbol | An instrument you expected to trade |
| `news.mandatory_source_problems` | `[]` | Anything listed: the news service has stopped or NSE's feed is failing. Restart the news service. |
| `news.entries_refused` | Any number (refusals are recorded, not errors) | Read `news.last_refusals` when a refusal surprises you |

A connected socket is never enough by itself. In market hours, health turns `degraded` if no subscribed instrument has had an accepted tick for 60 s, or if a subscription waits over 30 s for its acknowledgement.

The recorder writes `ALERT.txt` in the day folder, and rings the terminal bell, if the session is refused or the paper runtime fails.

### 2.3 Feed failure procedures

| Event | What the system does | What you do |
|---|---|---|
| Socket drops | Reconnects with back-off (1, 2, 5, 10, 30, 60 s), re-authenticates and re-sends every subscription. Candles across the gap are flagged `feed_outage`, and strategies refuse them. New risk is blocked while quotes are stale. **Open positions keep their stops**: stops act on the next print, and a gap through a stop fills at the worse price. | Watch `feed.outages`. Nothing, unless it lasts over a minute. |
| `auth_failed` / `ALERT.txt` | Stops the feed: only a new login helps. | Run the same command again with a fresh TOTP. The restart replays today's journals first, so nothing is duplicated. |
| Instrument silent or missing | Listed in `subscriptions.missing_or_silent`. Its candles have gaps, which are never filled. | Note it. The session report will be INCOMPLETE if it never ticked. |
| `runtime_failed` | Recording continues without the paper runtime. | Restart (the runtime replays from the journal). |
| The PC slept or crashed | Nothing: the process is gone. The journal keeps everything up to the last fsync. | Run the same command again. The gap is reported as feed down time, and the day will be INCOMPLETE. |
| `from the future` floods | Ticks are rejected (a fast PC clock). | Fix the clock (`w32tm /resync`), then restart. |
| Never | Not applicable | Delete or edit the journal; edit the ledger; approve or enable a strategy to "see something happen". |

## 3. End of day (after 15:40)

```bash
python -m india_quant.intraday session-report --date 2026-11-16
```

The verdict is **COMPLETE** only when all of these hold:
- **feed**: the recorder's report finds the whole session recorded, every subscription acknowledged, every instrument ticking, no outage over 60 s, and no journal damage;
- **exchange time**: the unit measured from the data equals the configured one;
- **universe**: each journal carries a classified universe;
- **ledger**: the hash chain verifies;
- **determinism**: a fresh replay gives the same signals, orders, risk decisions, fills and exits as the live run;
- **candles**: an independent rebuild matches the stored candles;
- **reconciliation**: clean, with no MIS position left open;
- **health**: the final health is ok.

Otherwise the verdict is **INCOMPLETE**, with every reason. Its fills are SIMULATED, and the report says so.

Then:
```bash
python -m india_quant.broker.kotak report --date 2026-11-16
```

| Evidence | Settles | Pass when |
|---|---|---|
| Report `timestamp last_trade_time: <one candidate>` | The exchange-time unit and epoch | Exactly one candidate. If it is not "seconds", set `config/intraday/intraday.json` `exchange_time.unit` / `offset_seconds` to it, change `status` from "assumed", and re-run `session-report` |
| Report decode problems | The decoder on real packets | None; or each listed and explained |
| Report instrument table: `book` column | The touch line carries a bid and ask | Most ticks have a book |
| Candle closes against the NSE bhavcopy (after 21:30) | The candles agree with the exchange's day | The day's last 1m close is near the bhavcopy close (the touch line may be sampled) |

Keep the whole day folder; the raw frames are the evidence.

## 4. What these sessions cannot prove

- That the touch line carries every trade (it may be sampled; ask Kotak).
- Any order behaviour. No order API is called, and none exists here.
- Overnight protection. Kotak's orders are DAY or IOC only, so a CNC position has no broker-side stop between sessions (docs/BROKER_SAFETY_SPEC.md).
- Any strategy's profitability. The paper fills are simulated, no strategy is approved, and one day is not evidence.

## 5. Questions that need Kotak's written answer

1. The session lifetime, and whether automating the daily TOTP and MPIN login is permitted.
2. The unit and epoch of `last_trade_time` and `last_update_time` (the recording measures it; ask for confirmation).
3. Whether the touch line is conflated or carries every trade, and the connection limit per user.
4. The full list of `ordSt` values.
5. The `tag` (`ig`) field: maximum length, allowed characters, uniqueness, and whether it can be searched.
6. Whether a 5xx or timeout on place can still mean "placed".
7. Whether a GTT, OCO or any multi-day stop is available through the API.
8. Whether `feedUrl` is always returned by MPIN validate.
9. Whether a self-written algorithm under 10 orders a second needs any registration beyond the generic Algo ID; static-IP and hosting rules for a home PC.
10. The order-update stream: heartbeat, replay after reconnect, and whether a trade (fill) stream exists.
11. The scrip master's columns: the meaning of each, and whether `pISIN`, tick size, lot size and freeze quantity are provided for `nse_cm`.
12. The numeric rate limits for each API.
