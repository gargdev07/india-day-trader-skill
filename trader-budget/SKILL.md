---
name: trader-budget
description: >-
  Budget Manager for NSE trades, in rupees. Sizes every position to your
  budget and your max loss per trade. Reads the trade plan from trader-exit
  (entry, stop, target), finds the whole shares that fit inside four limits
  (max loss per trade, position cap, max order, cash after your buffer), says
  which limit decided it, and writes ONE proposed bracket order (entry,
  stop-loss, target) to trader/orders.json, which trader-broker turns into
  Zerodha Kite place_order calls. A stop too far away for your max loss is a
  plain refusal, not a smaller order. Nothing is placed. Use when the user
  says "how many shares", "size this trade", "how much should I buy", "I have
  ₹1 lakh", "I only want to risk ₹1,000 a trade", "set my rules", "keep 10% in
  cash", or after /trader-exit writes a plan.
argument-hint: "[budget in rupees]"
---

# trader-budget

The Budget Manager turns a plan ("buy BAJAJ-AUTO at 10,402, stop 10,350")
into an exact order ("buy 7 shares"), inside rules the user sets once. The
stop decides the size: the further away the stop, the fewer shares. It writes
a proposal only. trader-risk checks it and trader-broker asks the user yes or
no. Day trading loses most people money. Sizing to a max loss keeps each loss
small; it does not make a trade win.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/size.py"                         # trader/plan.json + trader/config.json
python3 "${CLAUDE_SKILL_DIR}/size.py" --write                 # write trader/orders.json
python3 "${CLAUDE_SKILL_DIR}/size.py" --limit --write         # a limit order at the plan's entry
python3 "${CLAUDE_SKILL_DIR}/size.py" --limit 10400 --json    # a limit order at ₹10,400
python3 "${CLAUDE_SKILL_DIR}/size.py" --weights RELIANCE=40,TCS=60 --config split.json   # weights mode, below
```

`--now "2026-10-30 09:45"` pins the clock (IST). A plan for another day is
refused: make a new one with trader-exit.

## What it reads and writes

| file | what |
| --- | --- |
| `trader/config.json` | the rules (start from `config.example.json` in this folder) |
| `trader/plan.json` | the trade: entry, stop, target, setup, flat-by time (trader-exit writes it) |
| `trader/prices.json` | optional: a fresh price above the plan's entry means a bigger risk (trader-alerts writes it) |
| `trader/portfolio.json` | optional: its cash caps the size (trader-broker keeps it) |
| `trader/orders.json` | the one proposed bracket order it writes with `--write` |

## Step 1: set the rules once

If `trader/config.json` does not exist, copy `config.example.json` into
`trader/config.json` and ask the user for each value in plain words:

- **budget**: how many rupees this is for. Only money they can afford to lose.
- **cash_buffer_pct**: how much always stays in cash (default 10).
- **max_loss_per_trade_inr**: the most one trade may lose if the stop fills at the stop (default ₹1,000).
- **max_position_pct**, **max_order_inr**, **min_order_inr**: the biggest position (75% of the
  budget), the biggest order (₹80,000) and the smallest order (₹500).
- The day limits trader-risk enforces: **max_daily_loss_inr** (₹3,000), **max_trades_per_day** (3),
  **min_reward_risk** (1.0), **require_stop** (true), **no_entries_before** / **no_entries_after**
  ("09:30" / "15:00") and **flat_by** ("15:15"), all IST.
- **product**: `MIS` (intraday, the default) or `CNC` (delivery). **exchange**: `NSE`.
- **blocked**: symbols they never want to trade.
- Keep **paper** true (a dry run: Kite has no paper account) until they have watched the whole flow
  work on tickets that were never sent.

Intraday (MIS) leverage: brokers let you buy up to about 5 times your cash
intraday on many stocks. This pack ignores that on purpose: the size is
capped by your own budget, and `allow_margin` stays false.

## Step 2: size the trade

```bash
python3 "${CLAUDE_SKILL_DIR}/size.py" --write
```

Whole shares only (NSE cash trades whole shares). The size is the smallest
of four limits:

| limit | shares |
| --- | --- |
| max loss | `max_loss_per_trade_inr` / risk a share (entry minus stop) |
| position cap | budget x `max_position_pct` / entry |
| max order | `max_order_inr` / entry |
| cash | (budget minus the cash buffer) / entry, never more than the cash in `trader/portfolio.json` |

The entry it sizes at: the limit price with `--limit`. For a market order, the
plan's entry, or the price in `trader/prices.json` if it is fresh (under 15
minutes old) and higher. A price that ran up since the plan means a bigger
loss at the same stop, so fewer shares. A lower price never shrinks the risk.

It refuses, and writes no order, when: the size is zero shares, the order is
under the minimum, reward:risk is under `min_reward_risk`, the stop is not
below the entry, the target is not above it (the move already happened), the
plan is for another day, the symbol is blocked, or the plan is a short. Say
the reason to the user in one line.

## Step 3: show the user

Show the four limits, which one decided the size, the shares, the rupees and
the max loss at the stop. Say plainly that a stop is an order, not a
promise: in a fast market, or at a lower circuit, it can fill below the stop
or not at all. Costs (brokerage, STT, exchange charges, GST, stamp duty) come
on top. Then hand over to `/trader-risk`.

## Example: BAJAJ-AUTO, Friday Oct 30 2026

Opening-range breakout: entry ₹10,402 at 9:45 AM, stop ₹10,350 (the
opening-range midpoint), target ₹10,506 (2R). Risk ₹52 a share. The example
config: ₹1,00,000 budget, 10% cash buffer, ₹1,000 max loss.

| limit | the math | shares |
| --- | --- | --- |
| max loss | ₹1,000 / 52 | 19 |
| position cap | 75% of ₹1,00,000 = ₹75,000 / 10,402 | **7 (decides it)** |
| max order | ₹80,000 / 10,402 | 7 |
| cash | ₹1,00,000 minus ₹10,000 = ₹90,000 / 10,402 | 8 |

7 shares = ₹72,814. Max loss at the stop: 7 x 52 = ₹364. It writes:

```json
{"symbol": "BAJAJ-AUTO", "side": "buy", "qty": "7", "type": "market", "time_in_force": "day",
 "order_class": "bracket", "take_profit_limit_price": "10506.00", "stop_loss_stop_price": "10350.00",
 "why": "opening-range breakout on BAJAJ-AUTO: 7 shares, bound by your position cap (7 x 52.00 = ₹364 at the stop)",
 "plan": {"entry": 10402.0, "stop": 10350.0, "target": 10506.0, "risk_per_share": 52.0, "max_loss": 364.0,
          "setup": "orb", "entry_time": "9:45 AM", "flat_by": "15:15"}}
```

This is the pack's own order shape. trader-broker turns it into a Kite
`place_order` for the entry, then an SL-M stop once the entry fills; the
target is watched by trader-alerts. `why` and `plan` are notes for
trader-risk and trader-broker and are never sent to Kite. A high-priced
stock is capped by the position limit long before the max loss: here the
trade risks ₹364, not the ₹1,000 allowed.

## Weights mode (kept from v1)

`--weights RELIANCE=30,HDFCBANK=25` or `--targets FILE`
(`targets.example.json` here) splits a budget across a list by weight: the
cash buffer comes off the top, weights are renormalised to 100, any stock
over `max_position_pct` is pinned at the cap and its excess shared out,
slices under the minimum order are dropped, and amounts round to whole
rupees. NSE trades whole shares, so keep `"fractional": false` and give
prices (`--prices trader/prices.json`). These are plain buys with no stop:
trader-risk blocks them while `require_stop` is true and counts each one
against `max_trades_per_day`. Use a separate config (`--config`, with
`"product": "CNC"`) for a long-term delivery split.

## Rules

- Proposals only. This skill never calls a broker tool.
- Never size money the user has not said is for this. Ask for the budget and the max loss.
- Every number comes from the config, the plan or the prices. Nothing is guessed.
- No projections: never say what a trade will make. A target is a plan, not a forecast.
- Free Yahoo prices are unofficial and can lag. The broker's price is the one that fills.

## What it never does

It never places, approves or schedules an order, never raises a limit on its
own, never shrinks a stop to fit more shares, and never sizes options,
margin or short positions.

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
