---
name: trader-exit
description: >-
  Exit Planner for NSE stocks. Sets your stop and your target before you
  enter, so you know when to get out. Reads the entry from trader-entry (or a
  price you give), puts the stop at the opening-range midpoint by default (or
  the range low, your price, a percent, or a multiple of the ATR), rounds it
  down onto NSE's tick grid, and sets the target at 2R (or 1R, or your price).
  Refuses a stop at or above the entry, a target at or below it, or a stop too
  tight to survive the spread, and says why. Square-off (flat by) 15:15 IST.
  Writes trader/plan.json for the Time Machine, the Budget Manager and Price
  Alerts. Long side only. Use when the user says "where's my stop", "set my
  stop and target", "plan the exit", "when do I get out", "stop loss", "SL",
  "what's my R", "risk reward", or right after /trader-entry triggers, before
  /trader-timemachine.
argument-hint: "[--stop or-mid|or-low|price:X|pct:X|atr:K] [--target 2R|1R|price:X]"
---

# trader-exit

The Exit Planner decides how a trade ends before it starts. The stop is where
the setup has failed. The target is where you take what you came for. Both
are set BEFORE the entry, written down and handed on, so nobody has to decide
anything in the middle of a fast move. A stop is a plan, not a guarantee: a
gap, a fast market or a circuit can fill past it, or not at all. Day trading
loses most people money, and a neat plan does not change that.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/exit.py" plan                          # trader/entry.json: midpoint stop, 2R target
python3 "${CLAUDE_SKILL_DIR}/exit.py" plan --stop or-mid --target 1R --write
python3 "${CLAUDE_SKILL_DIR}/exit.py" plan --stop atr:1.5           # needs the session's bars (Yahoo or --offline)
python3 "${CLAUDE_SKILL_DIR}/exit.py" plan --symbol BAJAJ-AUTO --entry 10402 --or-high 10386 --or-low 10314
python3 "${CLAUDE_SKILL_DIR}/exit.py" show                          # the current trader/plan.json
```

Other flags: `--flat-by 15:15`, `--json`, `--now "2026-10-30 09:45"` (IST),
`--entry PRICE` with a waiting entry.json to plan ahead, `--setup level`,
`--offline FILE` (a saved Yahoo chart JSON for an ATR stop).

## What it reads and writes

| file | what |
| --- | --- |
| `trader/entry.json` | the trigger from trader-entry: symbol, entry price, time, bar, opening range |
| `trader/config.json` | `flat_by` (15:15) and `min_reward_risk` (1.0: a note here, trader-risk enforces it) |
| Yahoo chart API | only for an `atr:K` stop: the session's bars up to the entry bar, free and unofficial |
| `trader/plan.json` | with `--write`: entry, stop and its rule, target and its R, risk a share, reward:risk, flat by. trader-timemachine, trader-budget and trader-alerts read it |

## Stops and targets

| stop | where it goes |
| --- | --- |
| `or-mid` | the opening-range midpoint (the default for an opening-range breakout) |
| `or-low` | the opening-range low: wider, so fewer shares for the same max loss |
| `price:X` | your price |
| `pct:X` | X percent under the entry |
| `atr:K` | K times the 14-bar ATR under the entry, on the session's bars up to the entry bar. With fewer than 14 bars by then it averages all of them and says so |

A level setup has no opening range to lean on, so it needs a stop you name.

- **NSE tick sizes.** An order price off the tick grid is rejected by the
  exchange, so prices snap to it. The tick depends on the price (NSE's bands
  from April 15 2025, reviewed monthly): under ₹250 ₹0.01; ₹250 to ₹1,000
  ₹0.05; ₹1,000 to ₹5,000 ₹0.10; ₹5,000 to ₹10,000 ₹0.50; ₹10,000 to
  ₹20,000 ₹1; above ₹20,000 ₹5. The band is read from the entry price.
- **Rounding.** The stop rounds AWAY from the entry onto the grid (down, for
  a long). Risk = entry minus stop. Target = entry + R x risk, rounded half
  up onto the grid. `2R` by default; `1R`, `1.5R` or `price:X` also work.
- **Refused, with the reason.** A stop at or above the entry. A target at or
  below it. A risk under 0.05% of the price: too tight to survive the
  spread. An entry.json that has not triggered (unless you give `--entry`).
  A short: this pack plans longs only.
- **Flat by.** 15:15 IST by default (or `flat_by` in the config): out by
  then, win or lose, no overnight hold. Brokers square off intraday (MIS)
  positions themselves from about 3:20 PM (Zerodha charges for it), so plan
  to be out before they do it for you. An entry at or after the flat-by time
  is refused.
- **Circuits.** Every NSE stock has a daily price band (2 %, 5 %, 10 % or
  20 %; none for F&O stocks, which have dynamic bands). A stock that hits its
  lower circuit can have no buyers: a stop there may not fill at all. Name it
  when the stop sits near the band.

## Steps

1. Run it right after `/trader-entry` triggers. Before that, `--entry PRICE`
   plans ahead at the level you expect.
2. Use the default stop for an opening-range breakout unless the user names
   another. A level setup needs one: ask.
3. Run `exit.py plan --write`. Read back the entry, the stop and its rule,
   the target and its rule, the risk a share, reward:risk and flat by.
4. If it refuses, say the reason and the fix (a wider stop, a farther
   target). Never loosen anything on your own.
5. Say once that the stop is a plan, not a guarantee.
6. Hand off to `/trader-timemachine` to replay the plan, then `/trader-budget`
   to size it to the max loss per trade. Offer `/trader-alerts` for the stop,
   the target and the flat-by time (the target is watched by an alert, not a
   resting order: see trader-broker).

## Example: BAJAJ-AUTO, Friday Oct 30 2026

The entry is ₹10,402 at 9:45 AM (the 9:40 bar, bar 5) and the opening range
is ₹10,314 to ₹10,386. `exit.py plan --stop or-mid --target 2R --write`:

```
Exit plan: BAJAJ-AUTO long, Fri 2026-10-30, opening-range breakout on 5-minute bars
  Entry         ₹10,402.00 at 9:45 AM (bar 5)
  Stop          ₹10,350.00  opening-range midpoint: (₹10,386.00 + ₹10,314.00) / 2 = ₹10350
  Target        ₹10,506.00  2R (two times the risk)
  Risk a share  ₹52.00 (0.50% of the entry)
  Reward:risk   2.0
  Flat by       15:15 IST, win or lose: no overnight hold
```

The stock trades above ₹10,000, so its tick is ₹1 and both prices are whole
rupees. trader-budget then sizes it: a ₹1,000 max loss per trade allows
floor(1000 / 52) = 19 shares, before the position cap.

## Rules

- The stop and the target are set before the entry, never after.
- Never move a stop further from the entry once the trade is on.
- Plain numbers only: entry, stop, target, risk a share, reward:risk. It
  never prints a P&L or a return.
- Nothing here promises winning trades or money. A 1R target is not a
  prediction that the price gets there.
- Long side only.

## What it never does

It never places an order, never sizes a position, never widens a stop to
make a plan pass, and never calls a stop a guarantee.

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
