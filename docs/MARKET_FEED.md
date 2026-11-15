# Market feed, step 1: recording Kotak Neo market data

This step **records** a broker's live market data and **measures** it. It does nothing else:

- There is no engine connection.
- There are no strategies.
- There is no order code. `tests/test_market_feed.py` fails if any order endpoint appears in `india_quant/broker`.

The production paper engine, its ledger and the 21:30 data run are untouched, and none of them imports this package.

## Why record first

Several facts that real-time paper trading depends on are not documented by Kotak:

- **The unit of the exchange timestamps.** Kotak's docs say to treat them as "opaque 64-bit integers".
- **Whether the touch line carries every trade or a sample.**
- **How often the feed drops.**
- **Whether a reconnect loses ticks.**

A recorded session answers all four. Candles (step 2) and the live paper engine (step 3) come only after that.

## Layout

| File | Role |
|---|---|
| `india_quant/broker/feed.py` | Broker-neutral types: `InstrumentRef`, `Tick`, `FeedStatus`, plus the `MarketDataProvider` and `BrokerSession` interfaces. |
| `india_quant/broker/journal.py` | The append-only journal of raw frames. |
| `india_quant/broker/kotak/protocol.py` | The native_batch wire format: frame splitting, packet decoding, control messages. |
| `india_quant/broker/kotak/session.py` | TOTP login, then MPIN validate. Secrets are held in memory only. |
| `india_quant/broker/kotak/feed.py` | The socket client: authenticate, subscribe, receive, reconnect and resubscribe. |
| `india_quant/broker/kotak/instruments.py` | The scrip master: NSE symbol to Kotak token. A malformed token, an ambiguous match or a changed file layout is refused with its reason. |
| `india_quant/broker/universe.py` | The classified universe: each instrument's class from NSE's own data, with the reason (see below). |
| `india_quant/broker/kotak/preflight.py` | The closed-market preflight: 12 checks, a deliberate disconnect, and a scan of its own output for secrets. |
| `india_quant/broker/kotak/recorder.py` | Ties the session, feed and journal together; writes `status.json`. |
| `india_quant/broker/kotak/report.py` | Decodes a recorded day and measures it. |

Sources, read on 2026-11-14:
- Kotak-Neo/Kotak-Neo `docs/getting-started.md` and `docs/market-data-apis/websocket.md`.
- `docs/troubleshooting.md`.
- The official SDK kotak-neo-python v3.0.13 (`neo_api_client/websocket/feed/protocol.py`, `client.py`, `models.py`).

The decoder was written from the doc's byte offsets. The tests build their packets at those offsets byte by byte, so the decoder is checked against the doc rather than against itself.

## Running it on a trading day

This needs Python with `websockets` (`pip install -e .[feed]`; it is already installed here) and Kotak Neo Trade API access:
- an access token from **NEO → More → TradeAPI → API Dashboard**;
- TOTP registered there;
- your MPIN.

No static IP is needed: Kotak checks the IP only on order APIs.

```bash
python -m india_quant.broker.kotak record --top 50 --data-root ../qdata --until 15:40
```

- Start it before 09:00 to capture the pre-open.
- It prompts for the access token, mobile, UCC, TOTP and MPIN, **all at hidden prompts** (nothing is echoed). None of them can come from the command line or the environment, so none reaches shell history or a process listing. On a terminal that cannot hide input, Python warns before reading.
- **Nothing is saved.** The auth message is never journaled, and a test scans every written file for the secrets.
- The terminal shows the UCC masked (`AB***`) and never the mobile number. A login error from Kotak is printed with every value you typed blanked out, in case the server echoes one.
- `--top 50` reads the last processed NSE session in `qdata` (read-only) for the 50 **classified equities** with the most traded value. The EQ series also carries ETFs: on 2026-11-13 the top 50 by traded value included LIQUIDBEES, GOLDBEES and SILVERBEES. These are skipped, and each skip is printed with its reason.
- Instead of `--top`, pass `--symbols RELIANCE,TCS`, `--symbols-file`, or raw `--tokens nse_cm|2885`.
- The Nifty 50 and Nifty Bank indices are recorded by default (`--index`).
- `--mode scrips` (the default) is the touch line: last price, volume, OHLC and the best bid and ask. `lite` is last price only; `depth` is 5 levels a side.
- The machine must stay awake until the stop time. The recorder stops at `--until`, on Ctrl+C, or when the session can no longer authenticate.

Recordings go to `$INDIA_QUANT_FEED_HOME`, else `<repository>/../market_feed/kotak/`, which is outside the repository, `qdata` and every engine home:

```
<home>/<date>/frames-<HHMMSS>-<pid>.jsonl          raw frames, text messages, sent subscriptions, lifecycle events
<home>/<date>/frames-<HHMMSS>-<pid>.meta.json      what was subscribed, mode, stop time
<home>/<date>/status.json                          live: connected, reconnects, ticks per instrument (every 5 s)
<home>/<date>/instruments/nse_cm-v1.csv            the scrip master that resolved the tokens
<home>/<date>/report.json                          written by the report command
```

After the session:

```bash
python -m india_quant.broker.kotak report --date 2026-11-16
```

## Instrument classification (the universe)

Every run prints and saves its universe (`<home>/<date>/universe-<HHMMSS>.json`), and writes it into each journal's `.meta.json`. Only class **EQUITY** may be traded by an equity-stock strategy. A strategy can name other classes (`instrument_classes`); none does today.

| Class | Rule (NSE data: the ISIN's issuer character, and the series) |
|---|---|
| EQUITY | Series EQ and a valid company ISIN (`INE…`, check digit verified), traded by NSE within the last 10 days of the reference |
| ETF | An `INF…` ISIN (a mutual fund unit), whatever the series. LIQUIDBEES, NIFTYBEES, GOLDBEES and SILVERBEES are ETFs |
| EQUITY_TRADE_FOR_TRADE | Series BE or BZ: delivery only, no intraday |
| SME_EQUITY | Series SM, ST or SZ |
| REIT / INVIT | Series RR / IV |
| PARTLY_PAID | An `IN9…` ISIN |
| GOVERNMENT_SECURITY | An `IN0…`–`IN3…` ISIN, or series GB, GS, TB or SG |
| DEBT / OTHER | Any other series |
| FUTURE / OPTION | `nse_fo` rows with option type XX / CE or PE. They are never in the cash universe |
| INDEX | Subscribed by name (`--index`): market context only, never orderable |
| UNKNOWN | Anything not provable. Examples: no NSE reference; a symbol not listed in EQ; no ISIN or an invalid one; ISINs that disagree on the class; a broker `pISIN` that is not NSE's; a token shared by two symbols; a symbol with two tokens; a raw `--tokens` entry; stale (NSE has not traded it recently) |

The reference is `qdata/processed/instruments_cash.parquet`, NSE's bhavcopy listings that the EOD pipeline validates; it is read only. Of its ISINs, all but one (`DUMMY`, on a debt listing) pass the ISIN check digit.

## The closed-market preflight

Nothing here has run against Kotak until you run it. Do this once on a non-trading day:

```bash
python -m india_quant.broker.kotak preflight --symbols RELIANCE,TCS --index "Nifty 50"
```

It runs 12 checks:
1. login;
2. session parsed;
3. feed URL from the login;
4. scrip master downloaded and parsed (the column list is printed);
5. unique tokens and the classified universe;
6. socket connected;
7. socket authenticated;
8. subscriptions accepted;
9. acknowledgements parsed;
10. a **deliberate disconnect** and reconnect;
11. resubscription, acknowledged again;
12. no secret in anything it wrote.

Its journal goes to `<home>/preflight/<date>/`, so it is never part of a day's recording, its report, or a restart's replay. A closed market sends no ordinary ticks, so the preflight never validates market data, and its report says so. The procedure is in docs/KOTAK_LIVE_SESSION_RUNBOOK.md §1.

If the scrip master's columns are not what the code expects, the command says so, keeps the file, and exits. Record with `--tokens nse_cm|<token>,...` until the columns are mapped. Raw tokens are recorded but are never tradable (UNKNOWN).

## What the report measures

- **Coverage** (the first lines of the report):
  - every subscribed instrument (from the `.meta.json` beside the journal) is compared with what actually ticked;
  - **MISSING**: subscribed, but no tick was recorded;
  - **INCOMPLETE**: the first tick inside 09:15 to 15:30 came more than 300 s late, the last came more than 300 s early, or the instrument went quiet for more than 300 s;
  - subscription acknowledgements that did not say SUBSCRIBED are listed;
  - the verdict is COMPLETE only when **every** condition below can be established; otherwise it is NOT COMPLETE, and each failed condition is printed as a reason:
    - the subscription list (`.meta.json`) exists, and the report is run after 15:30;
    - every recorder run has an **end marker**. The recorder writes one whenever it stops under its own control: at the stop time, on Ctrl+C, or on a failure, saying which. A run without one was killed, crashed, slept or lost power;
    - the last run's end marker says its requested stop time was reached, and that stop time is at or after 15:30;
    - every connection had every requested subscription acknowledged, and no acknowledgement was refused;
    - inside 09:15 to 15:30 the feed was never down for more than 60 s. Down time runs from a disconnect, an auth failure, an end marker, or a run's last entry when it has no end marker, until the next subscription, and also covers a late start. Every stretch is listed, including short ones;
    - no instrument is missing or incomplete, and the journal is undamaged.
  - A run killed at 15:27 whose last ticks are within 300 s of the close is therefore NOT COMPLETE: it has no end marker, and the feed was down from 15:27 to 15:30.
- **Per instrument:**
  - ticks;
  - duplicates (consecutive identical content);
  - exchange-time regressions;
  - the longest silence between 09:15 and 15:30;
  - the price range and last volume;
  - how many ticks carried a full bid and ask.
- **The feed:** connections, reconnects, silent stretches (no frame for 30 s), auth failures, decode problems and journal damage.
- **Timestamp calibration:** for `last_trade_time` and `last_update_time`, it measures the median lag (receive time minus exchange time) under each candidate:
  - Unix seconds, milliseconds, microseconds or nanoseconds;
  - IST wall-clock seconds stored as if they were UTC;
  - seconds since 1980-01-01 (NSE's own epoch), in UTC and in IST.

  A candidate is plausible when its median lag lies between -5 s and +300 s; the verdict names it only when exactly one is. Kotak's "never traded" value, -2,209,008,600 (1900-01-01 IST), is read as 0 and left out.

The report reads the journal one entry at a time, so a large day does not need to fit in memory.

## Behaviour on failure

| Event | What the recorder does |
|---|---|
| Socket drop, network error, server unreachable | Journals `disconnected`, backs off 1, 2, 5, 10, 30 then 60 s, reconnects, authenticates again, re-reads the dividers, and re-sends **every** subscription. Kotak's server keeps none across connections. Each step is journaled. |
| Auth refused (1120) or the session is no longer valid | Journals `auth_failed`, stops and does **not** retry. Only a new login with a fresh TOTP can fix it. It rings the terminal bell, prints a banner and writes `ALERT.txt` in the day's folder. Nothing else notifies you, so check on an unattended recording. |
| A fault in the live decoder (it only feeds `status.json`) | Counted, journaled once as `decode_error`, and the recording continues without reconnecting. The raw frame is already saved. |
| `status.json` cannot be written (open in another program) | A warning; the recording continues. |
| No frame for 30 s | Journals `silent` once per stretch. A quiet market and a stalled feed look the same from inside; the report shows which. Dead connections are found by the WebSocket ping (20 s interval, 20 s timeout). |
| Crash or power loss | The journal is flushed every line and fsynced every second. At most one partial last line is left; the report shows it and skips it. A restart writes a new journal file and never appends to the old one. |
| A packet the decoder does not know, or a truncated packet | Counted as a decode problem. The rest of the frame is still decoded, and the raw frame stays in the journal for a later decoder. |
| A second recorder on the same home | Refused by the lock. |

## Doc and SDK disagreements, kept visible

- **The mini touch line's `close_price`.** The doc says it is not divided; the SDK divides it. We divide it and keep the raw integer (`close_raw`). A recorded session settles this against NSE's previous close.
- **Kotak's auth reply 1119.** The doc says it "is not by itself" success. The SDK accepts it like 1117, and so does this client, recording which one arrived.

## Known protocol uncertainties (re-checked 2026-11-15)

| Item | What is known | How it is settled |
|---|---|---|
| Exchange timestamp unit and epoch | The websocket doc says "integer epoch values exactly as the exchange sends them", with no unit | The report measures it from the data (one plausible candidate). The config says "seconds", status **assumed**, until then |
| Price scaling | raw / divider; dividers come from the auth reply (default 100) | Documented; decoded and tested at the doc's offsets |
| Acknowledgement | 1109, with per-key data when `ack_symbol` is true; **not guaranteed to arrive before the first tick** | Preflight checks 9 and 11, and the per-instrument subscription status in telemetry |
| Heartbeat | No application ping; rely on WebSocket ping/pong | ping_interval / ping_timeout of 20 s; `silent` after 30 s without a frame |
| Subscription limit | 3,000 tokens per client, cumulative | Refused before sending (`SubscriptionLimit`) |
| Scrip master columns | Undocumented, but the real nse_cm file (2026-11-16) has 80 columns, including pSymbol, pTrdSymbol, pGroup, pISIN, pInstType, dTickSize (paise), lLotSize, lFreezeQty, iMaxOrderSize and the circuit bands in paise. The SDK reads `pSymbolName`, `pExpiryDate` (epoch s), `pOptionType` (XX is a future) and `dStrikePrice;` (rupees × 100) | `pSymbol` / `pTrdSymbol` required; any `pISIN` must agree with NSE's; the preflight prints the real columns |
| The old v2 SDK repository | Kotak-Neo/Kotak-neo-api-v2 is disabled on GitHub | No longer used as a source |

## Acceptance for step 1

1. A full session, 09:00 to 15:40, recorded for 20 to 50 liquid NSE names plus the two indices: the report's coverage line says COMPLETE. An illiquid name can legitimately be quiet for more than 300 s, which is why the list should be liquid names; any INCOMPLETE line is explained by hand.
2. The report's timestamp verdict names one candidate (not "unresolved").
3. Every disconnect in the session is followed by a reconnect and a resubscription in the journal, and nothing is lost without a record.
4. Decode problems are zero, or each one is explained.

## Not in the recorder

The recorder only records. Candles, engine events and paper fills on live quotes are the intraday runtime's job (docs/INTRADAY.md).

Not built anywhere: any order API, and the order and position stream (docs/BROKER_SAFETY_SPEC.md).

Live trading stays locked: `india_quant.safety.LIVE_TRADING_ENABLED = False`.
