---
name: trader-scanner
description: >-
  Chart Scanner for Indian stocks (NSE). Scans thousands of charts for setups:
  opening-range breakouts, flags, oversold bounces. Builds the list of
  NSE-listed EQ-series stocks from NSE's EQUITY_L.csv, runs a pre-market scan
  of daily closes (20-day closing-high breakout, bull flag, reclaimed the
  20-day average, oversold, oversold bounce) and an intraday opening-range
  breakout scan on 5-minute bars (9:15 IST open), then writes
  trader/watchlist.json for trader-news and trader-entry. Free Yahoo data
  (.NS symbols), bar by bar. Use when the user says "scan the market", "scan
  NSE", "find me setups", "what is breaking out", "opening range breakouts",
  "scan for bull flags", "oversold stocks", "pre-market scan", "build my
  watchlist", "what should I look at today", or at the start of an Indian
  trading day before /trader-news.
argument-hint: "[universe | daily | orb] [--at HH:MM]"
---

# trader-scanner

The Chart Scanner is the first step of a day trade. It reads thousands of
free charts and lists the ones that match a rule. That is all it does. A scan
is a list of charts that match a rule, not a list of stocks to buy, and a
setup on a chart is not a prediction. Most people who day trade lose money
(SEBI's study of FY23 found about 7 in 10 individual intraday traders in the
cash market lost money); the scanner does not change that. It only saves you
from flipping through 2,000 charts by hand.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/scan.py" universe                           # -> trader/universe.txt
python3 "${CLAUDE_SKILL_DIR}/scan.py" daily                              # before the open -> trader/watchlist.json
python3 "${CLAUDE_SKILL_DIR}/scan.py" daily --symbols "RELIANCE,TCS,M&M" # or --watchlist FILE, --limit 200
python3 "${CLAUDE_SKILL_DIR}/scan.py" orb                                # after 9:35 AM IST -> trader/watchlist.json
python3 "${CLAUDE_SKILL_DIR}/scan.py" orb --at 10:00                     # cut the clock at 10:00 AM IST
python3 "${CLAUDE_SKILL_DIR}/scan.py" orb --watchlist trader/watchlist.json --json
```

Quote a symbol with `&` in it (`"M&M"`) so the shell leaves it alone.

Flags: `--min-price 50` (rupees) and `--min-volume` (daily 500,000 shares,
orb 0), `--or-minutes 15`, `--max-confirm 200` (orb stage 2),
`--now "2026-10-30 10:00"` (IST) to pin the clock, `--offline PATH` to read
saved Yahoo files, `--no-write`, `--show N`, `--json`. Exit code 0 when the
scan found something, 1 when it found nothing or could not run (the reason
is one plain line).

## What it reads and writes

| file | what |
| --- | --- |
| `trader/universe.txt` | written by `universe`: one `SYMBOL\|Name` a line, read by `daily`, `orb`, trader-news and trader-flows (company names) |
| `trader/watchlist.json` | written by `daily` and `orb`: `mode`, `as_of`, `universe`, `scanned`, `failed`, `hits[]`. trader-news and trader-entry read `hits[].symbol` |
| `trader/config.json` | read by `orb`: `no_entries_after` (default 15:00) |

## The universe

`universe` downloads `EQUITY_L.csv` from nsearchives.nseindia.com (NSE's
list of listed equities, a plain file, no login) and keeps a row when:

1. Its series is `EQ`. `BE` and `BZ` are trade-for-trade: every buy must be
   taken as delivery, so they cannot be day traded. SME stocks and ETFs are
   in other NSE files and never enter.
2. It is a plain NSE symbol: letters, digits, `&` and `-` (RELIANCE, M&M,
   BAJAJ-AUTO, 3MINDIA).

On the Nov 1 2026 file: 2,620 rows, 2,357 kept (230 BE, 33 BZ dropped).
Symbols stay NSE's own everywhere in the pack; only the Yahoo request adds
`.NS` (and encodes `&`: `M%26M.NS`).

## The daily scan (before the open)

Yahoo's spark endpoint returns closes for 20 symbols a request, so 2,357
symbols take 118 requests (about a minute with the polite 0.3 s pause).
Liquidity comes from the spark meta: last price at least `--min-price` (₹50)
and last session's volume at least `--min-volume` (500,000 shares). Run it
before 9:15 AM or after 3:30 PM IST: during the session the volume is the
day's so far, and today's daily bar is left out until the close.

The setups are computed from daily closes only (spark has no highs or lows):

| setup | the rule on closes |
| --- | --- |
| `breakout_20d` | the last close is above every close of the 20 sessions before it |
| `bull_flag` | up more than 10 % over the 10 sessions before the last 5, then the last 5 closes inside a 5 % range |
| `reclaim_ma20` | the close before was under its 20-day average, the last close is above it |
| `oversold` | RSI 14 (Wilder) under 30 |
| `oversold_bounce` | RSI 14 was under 30 yesterday and today closed up |

Hits are listed most traded first (price times volume).

## The opening-range breakout scan (during the session)

NSE's cash market trades 9:15 AM to 3:30 PM IST (the 9:00 to 9:08 pre-open
call auction sets the opening price and is not a bar). The opening range is
the first `--or-minutes` (15) of the session: the 9:15, 9:20 and 9:25
five-minute bars. A hit is the first completed 5-minute bar to CLOSE above
the range high, at that bar's close time.

1. Stage 1, every symbol: spark closes of today's 5-minute bars, 20 a
   request. A chart goes on only if a completed bar after the range closed at
   or above the highest close of the range (a necessary condition, so no
   breakout is lost).
2. Stage 2, each candidate: the v8 chart with real highs and lows, one
   request each. Range high = the highest high of the range bars, range low =
   the lowest low. Stage 2 checks at most `--max-confirm` (200), the most
   traded first, and prints PARTIAL with the count it skipped.
   `--max-confirm 0` checks them all.

A chart is usable only when every 5-minute bar from 9:15 to the cutoff is
there. On NSE a missing bar is a quiet stock, a halt, or a stock frozen at
its upper or lower circuit (price band): a circuit-locked stock cannot be
bought or sold at all, so it is right that it drops out. Null closes are
dropped, a bar off the 5-minute grid (the live tick) is dropped, and a bar
counts only once it is complete. Before 9:35 AM, on a weekend or an NSE
holiday, after the close, or after `no_entries_after` (an expired setup) it
prints one plain line and writes nothing.

## Data and limits

- Yahoo's chart and spark endpoints are free, unofficial and can lag. Bars are
  5-minute bars, never tick by tick. query2 first, query1 on a 429 or 5xx,
  one retry after a 5-second wait on a 429.
- Partial results are said as partial. Never round a partial scan up to
  "the whole market".
- NSE holidays for 2026 from NSE circular 212/2025 plus the Jan 15 2026
  Maharashtra election holiday. Muhurat trading (Diwali, an evening session
  on a Sunday) is not modelled. For 2027 add NSE's next circular to the
  `NSE_HOLIDAYS` table in each tool.

## Steps

1. Once a week or so: `scan.py universe`.
2. Before the open: `scan.py daily`. Tell the user the counts (fetched,
   liquid, scanned, hits) and the top few by setup.
3. After 9:35 AM IST (10:00 is a common check): `scan.py orb`. Tell the user
   how many usable charts broke their range and when, and that a later hit
   is closer to the price now.
4. The user picks one chart. Hand it on: `/trader-news TICKER` (what is moving
   it), then `/trader-entry TICKER` (the entry bar by bar). Never pick for them.

## Example: Friday Oct 30 2026, live Yahoo data

```
python3 scan.py orb --symbols "RELIANCE,M&M,BAJAJ-AUTO,TCS,HDFCBANK,INFY,SBIN,TATASTEEL,ITC,LT" --now "2026-10-30 10:30" --min-price 0
Opening-range breakout scan, Fri 2026-10-30 10:30 AM IST: 15-minute range (9:15 to 9:30 AM), 5-minute bars, Yahoo.
Fetched 10 of 10 charts; 8 usable; 6 candidates, 6 confirmed with real highs and lows.
2 of 8 charts closed above their opening-range high by 10:30 AM:
   9:35 AM  TCS        ₹2,521.30  range 2,500.80 to 2,520.20  +0.04% over
   9:45 AM  BAJAJ-AUTO ₹10,402.00  range 10,314.00 to 10,386.00  +0.15% over
```

Two of the ten had a missing 5-minute bar that morning and were left out.
BAJAJ-AUTO's range is the 9:15 to 9:25 bars, high 10,386, low 10,314; the
9:40 bar closed at 10,402, 0.15 % over the high, at 9:45 AM. The user picks
it and Claude hands it to `/trader-news BAJAJ-AUTO`, then
`/trader-entry BAJAJ-AUTO`.

## Rules

- Say what was scanned: how many symbols, how many charts came back, how many
  were usable, and the time of the data.
- Say "matched a rule", never "a buy", "a winner" or "a good trade".
- Never print a P&L, a return or a profit figure.
- A hit is stale once the price has moved on. Re-run before acting on it.

## What it never does

It never places, sizes or checks an order, never says which stock to buy,
never calls data real time, and never promises that a setup works.

## Safety

- Education and tooling, not financial advice. A PASS is a rules check, not a recommendation.
- Dry run by default (`"paper": true`): Zerodha Kite has no paper account, so nothing is sent to the
  broker until the user sets `"paper": false` in their own config. Going live is the user's decision.
- Nothing in this pack places an order except trader-broker, and only when all three hold: trader-risk
  passed that exact order today, the user typed an explicit yes for that one order in the chat, and the
  user clicked Allow once on Claude's own card for the Kite `place_order` call. Never set an order tool
  to "Always allow".
- Intraday (MIS) cash-market stocks only by default. No F&O, margin (MTF), short selling or leverage
  unless the config allows it and the user confirms.
- Kite login happens on Zerodha's own page (the connector's `login` tool). Never paste a password,
  TOTP, PIN, API key or access token into the chat.
