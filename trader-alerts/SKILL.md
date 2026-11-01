---
name: trader-alerts
description: >-
  Price Alerts and the NSE clock. Rings when a price, a stop, a target or the
  opening bell hits. Turns the trade plan into three alerts in one go (the
  stop, the target and "flat by close" at your 15:15 IST square-off), plus
  above / below / stop / target levels, percent moves from the previous
  close, any time of day, and the NSE opening bell, each ringing once so you
  are not spammed. Knows NSE hours (9:15 to 3:30 IST) and the 2026 trading
  holidays, works out IST itself, fetches free delayed quotes (Yahoo, .NS)
  one symbol at a time, and writes trader/prices.json for sizing and the risk
  check. With Zerodha Kite the target alert is the cue to close the trade.
  Use when the user says "alert me when", "tell me if RELIANCE hits", "watch
  my stop", "watch my trade", "remind me to square off by 3:15", "is the
  market open", "is NSE open today", "when does the market open", "get me a
  price", or right after /trader-exit writes a plan.
argument-hint: "[NSE symbol] [price]"
---

# trader-alerts

Price Alerts watches the numbers so the user does not have to stare at a
chart. An alert is information, never an order: when an alert rings, nothing
is bought or sold by this skill. With Zerodha Kite the SL-M stop order sits
at the broker and does the stopping; the target is NOT at the broker (see
trader-broker), so the target alert is the user's cue to close, and the
flat-by alert says when to be out.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/alerts.py" clock                          # NSE open or closed, next open
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --from-plan                # stop, target, flat by close from trader/plan.json
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --opening-bell
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --symbol BAJAJ-AUTO --stop 10350
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --symbol BAJAJ-AUTO --target 10506
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --at 15:15 --label "flat by close" --before-close
python3 "${CLAUDE_SKILL_DIR}/alerts.py" add --symbol RELIANCE --pct 3
python3 "${CLAUDE_SKILL_DIR}/alerts.py" check                          # exit 0 = something rang
python3 "${CLAUDE_SKILL_DIR}/alerts.py" quote RELIANCE "M&M" --write   # -> trader/prices.json
python3 "${CLAUDE_SKILL_DIR}/alerts.py" quote --holdings --write       # portfolio + plan symbols
python3 "${CLAUDE_SKILL_DIR}/alerts.py" list
python3 "${CLAUDE_SKILL_DIR}/alerts.py" reset bajaj-auto-plan-stop
```

`--now "2026-10-30 15:15"` pins the clock (IST) for `clock` and `check`;
`--offline DIR` reads saved quote files instead of the network.

## What it reads and writes

| file | what |
| --- | --- |
| `trader/plan.json` | the trade from trader-exit, for `add --from-plan` |
| `trader/alerts.json` | the rules (`alerts.example.json` in this folder) |
| `trader/state/alerts.json` | which rules rang and when, so each rings once |
| `trader/prices.json` | the latest quotes, merged in, for trader-budget and trader-risk |
| `trader/portfolio.json` | the symbols held, for `quote --holdings` |

## Rule types

| type | rings when | rings again |
| --- | --- | --- |
| `above` / `target` | price at or above `price` | after `reset`, or on its own if `"rearm": true` and the price fell back |
| `below` / `stop` | price at or below `price` | same |
| `pct_move` | moved `pct` percent from the previous close (or `ref`), optional `direction` up or down | once per day at most |
| `time` | the IST clock passed `at` ("15:15") on a trading day | once per trading day |
| `opening_bell` | NSE is open | once per trading day |

A rule with `"date"` is watched on that IST date only; `--from-plan` rules
carry the plan's date, so yesterday's stop never rings today.

## Quotes

- `yahoo` (the only source): `query2.finance.yahoo.com/v8/finance/chart/<SYMBOL>.NS`,
  an unofficial free JSON endpoint, one request per symbol, half a second
  apart. On a 429 it waits and tries once more; on a 429 or a 5xx after that
  it tries `query1`. (The US pack's Stooq fallback has no NSE stocks.)
- Free quotes are unofficial, delayed and can lag. They are fine for alerts
  and for checking a size, not for timing an order. The broker's price is the
  one that fills. Each price in `trader/prices.json` keeps its quote time, and
  trader-risk only uses one under 15 minutes old.
- If Yahoo is down, read the price from Kite (`get_ltp` or `get_quotes`,
  read only, `NSE:BAJAJ-AUTO`) and write it into `trader/prices.json` as
  `{"as_of": "...Z", "prices": {"BAJAJ-AUTO": 10402}}`.

## The NSE clock

Regular session 9:15 a.m. to 3:30 p.m. IST (a 9:00 to 9:08 pre-open call
auction sets the opening price), closed on weekends and on the 2026 trading
holidays from NSE circular 212/2025 plus CMTR 07/2026:

Jan 15 (Maharashtra municipal election), Jan 26, Mar 3 (Holi), Mar 26, Mar
31, Apr 3 (Good Friday), Apr 14, May 1, May 28 (Bakri Id), Jun 26
(Muharram), Sep 14 (Ganesh Chaturthi), Oct 2, Oct 20 (Dussehra), Nov 10
(Diwali Balipratipada), Nov 24 (Guru Nanak Jayanti), Dec 25.

Muhurat trading (Sunday Nov 8 2026, timings by NSE circular) is a special
evening session the clock does not model. NSE has no scheduled early
closes. IST is UTC+05:30 all year (no daylight saving), worked out in the
tool, never from the computer's own zone. For 2027 it says the holiday list
is unknown until NSE's next circular is added.

## Steps

1. Right after trader-exit writes the plan, run `add --from-plan`. Confirm
   the three alerts back to the user: the stop, the target and the flat-by time.
2. Run `check` while the trade is open: every few minutes from a Claude
   scheduled task or `/loop`. Each run fetches only the symbols in today's
   rules and rings each alert once. A check reads the latest delayed quote;
   it is not a live feed, and a price can pass a level between two checks.
3. Tell the user what rang in one line each. A stop alert means the SL-M
   order has probably filled: check `get_orders` / `get_positions` and record
   the fill with trader-broker. A target alert or "flat by close" means close
   what is still open: trader-broker `flatten` (cancel the open SL-M first),
   then trader-risk, then the user's yes. Never act for them.

## Example: BAJAJ-AUTO, Friday Oct 30 2026

Entry ₹10,402 at 9:45 AM, stop ₹10,350, target ₹10,506, flat by 15:15.
`add --from-plan` writes `bajaj-auto-plan-stop`, `bajaj-auto-plan-target`
and `bajaj-auto-flat-by` for that day. At 3:15 PM:

```
NSE OPEN (2026-10-30 15:15 IST, regular session).
ALERT BAJAJ-AUTO is ₹10350.00: at or below your stop ₹10350 (plan stop: opening-range midpoint).
ALERT Flat by close: it is 15:15 IST (set for 15:15), the market closes at 15:30. If BAJAJ-AUTO is still
open, close it: trader-broker flatten --symbol BAJAJ-AUTO builds the sell ticket, then trader-risk and your yes.
```

Each rings once. The next morning the plan's three alerts are no longer
watched; with `add --opening-bell`, the bell rings at 9:15.

## Rules

- An alert is a fact about a price or the clock. Say it as a fact.
- Never present a quote as live. Free quotes are delayed and unofficial.
- Confirm every new rule back to the user: symbol, type, level, day.

## What it never does

It never places, cancels or changes an order, never claims a quote is
live, and never predicts where a price is going.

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
