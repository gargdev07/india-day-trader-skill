---
name: trader-broker
description: >-
  Order Executor for Zerodha Kite. Sends approved orders to your broker, a
  dry run by default, never without your yes. Shows each order as a plain
  ticket (entry, stop-loss, target, the max loss at the stop) plus the exact
  arguments for the Kite MCP place_order call, records your yes word for
  word, then Claude's own Allow once / Deny card asks again. Kite has no
  intraday bracket order, so it places the entry, then a protective SL-M
  stop once the entry fills, and closes at the target through a flatten
  ticket. Builds the sell ticket that squares off a day trade by your
  flat-by time (15:15 IST), records fills, and logs each trade's max loss so
  trader-risk can hold the daily limit. Covers connecting Zerodha's official
  Kite MCP server (mcp.kite.trade) in Claude, logging in on Zerodha's page
  (never in chat) and setting order tools to "Needs approval". Use when the
  user says "place the order", "buy it", "execute", "send it to Zerodha",
  "send it to Kite", "close my position", "square off", "flatten", "get me
  out", "connect Kite", "connect Zerodha", or after /trader-risk passes.
argument-hint: "[order number]"
---

# trader-broker

The Order Executor is the only skill in this pack that can lead to a real
order, so it is the strictest. An order reaches the market only after three
separate gates, every time, for every order:

1. **trader-risk passed this exact order today** (matched by fingerprint).
2. **The user typed an explicit yes for this one order** in the chat.
3. **The user clicked Allow once** on Claude's own permission card for the
   Kite `place_order` call, which appears because that tool is set to
   "Needs approval".

Two yeses from the user, one PASS from the rules. No yes, no order. And
while `"paper": true` (the default) there is a fourth gate: nothing is sent
at all.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/ticket.py" show                     # every ticket, READY or not
python3 "${CLAUDE_SKILL_DIR}/ticket.py" approve --index 1 --reply "yes"
python3 "${CLAUDE_SKILL_DIR}/ticket.py" result --index 1 --status placed --broker-id ID --filled-qty 7 --filled-price 10404
python3 "${CLAUDE_SKILL_DIR}/ticket.py" fill --symbol BAJAJ-AUTO --side sell --qty 7 --price 10506
python3 "${CLAUDE_SKILL_DIR}/ticket.py" flatten --symbol BAJAJ-AUTO --qty 7
python3 "${CLAUDE_SKILL_DIR}/ticket.py" log
```

`ticket.py` never talks to a broker. It renders tickets, checks that a reply
is a real yes for that order, prints the exact Kite calls, builds the
flatten ticket, and keeps the log in `trader/state/broker.json`.
`--now "2026-10-30 09:45"` pins the clock (IST).

## What it reads and writes

| file | what |
| --- | --- |
| `trader/orders.json` | the proposed orders (trader-budget writes it; `flatten` replaces it) |
| `trader/config.json` | `paper` (true = dry run), `product` (MIS), `exchange` (NSE) |
| `trader/state/risk.json` | trader-risk's verdicts; only a PASS from today is READY |
| `trader/state/broker.json` | every yes, no, placed, failed and filled, with each entry's max loss |
| `trader/portfolio.json` | cash and shares, updated by `fill` and by `result --filled-qty` |
| `trader/plan.json` | the flat-by time for `flatten` |

## Live trading is disabled

`LIVE_TRADING_ENABLED = False` is a constant in `ticket.py` (and in
trader-risk and `india_quant/safety.py`). While it is False, any config with
`"paper": false` is refused before a ticket is even shown. No setting, flag or
request turns it on; it takes a reviewed code change. Never change it.

## Dry run first

Kite has no paper-trading account. So `"paper": true` in `trader/config.json`
(the default) means a **dry run**: `show` prints exactly what would be sent,
`approve` records the yes and tells Claude NOT to call `place_order`, and the
result is logged as `denied` with the note "dry run". Run the whole flow like
this for a few days. Only the user sets `"paper": false`, in their own file,
when they mean to trade real money. Never switch it for them. Even then,
trader-risk blocks every live entry until the strategy has PASSED the
go-live test (trader-backtest `validate`) in the last 30 days and the log
holds 20 days of dry-run tickets.

## Setup: Zerodha's Kite MCP server

Zerodha publishes an official MCP server: github.com/zerodha/kite-mcp-server,
hosted at `https://mcp.kite.trade/mcp`. Its tools include `login`,
`get_profile`, `get_margins`, `get_holdings`, `get_positions`, `get_orders`,
`get_order_history`, `get_trades`, `get_quotes`, `get_ltp`, `place_order`,
`modify_order`, `cancel_order` and the GTT tools.

1. Add it:
   - Claude Desktop: Settings > Developer > Edit Config, then add the block in
     `claude_desktop_config.example.json` here (it runs `npx mcp-remote
     https://mcp.kite.trade/mcp`; it needs Node.js). Restart Claude Desktop.
   - Terminal app: `claude mcp add --transport http kite https://mcp.kite.trade/mcp`.
2. Log in: ask Claude to run the Kite `login` tool. It returns a link to
   Zerodha's own login page. The user signs in THERE, with their own user
   ID, password and TOTP. **Nothing about the login goes in the chat**: never
   ask for a password, PIN, TOTP, API key, API secret or access token, never
   read one back, and if the user pastes one, tell them to delete the
   message and change it. A Kite session ends every day (early morning), so
   log in again each trading day.
3. **Set the tool permissions.** Customize > Connectors (or the terminal app's
   permission settings), open kite, and for each tool:
   - `place_order`: **Needs approval**. Never Always allow.
   - `modify_order`, `cancel_order`, `place_gtt_order`, `modify_gtt_order`,
     `delete_gtt_order`: Needs approval.
   - read-only tools (`get_profile`, `get_margins`, `get_positions`,
     `get_holdings`, `get_orders`, `get_order_history`, `get_trades`,
     `get_quotes`, `get_ltp`, `get_ohlc`, `search_instruments`): Always allow
     is fine.
   In the terminal app's settings: `"permissions": {"ask": ["mcp__kite__place_order",
   "mcp__kite__modify_order", "mcp__kite__cancel_order"]}`, and never put an
   order tool in `allow`.
4. Check it: ask Claude for `get_profile` and `get_margins` (read only) and
   confirm the account and the available cash with the user.
5. Zerodha's hosted server may leave out some order tools. If `place_order`
   is not in the tool list, the hosted server does not allow orders: the
   user can self-host kite-mcp-server with their own Kite Connect app
   (Zerodha charges for API access), or keep using the dry-run tickets and
   place orders by hand in the Kite app.

## How a bracket becomes Kite orders

Kite has no bracket order for intraday trades. GTT OCO (stop and target that
cancel each other) is documented for delivery (CNC) and F&O, not for
intraday (MIS). So one approved bracket becomes:

1. **The entry**: `place_order` BUY, `variety` regular, `exchange` NSE,
   `product` MIS, `order_type` MARKET (or LIMIT with `price`), `validity`
   DAY, `tag` daytrader.
2. **The stop, once the entry fills**: check `get_orders` (status COMPLETE,
   the filled quantity), then `place_order` SELL `order_type` SL-M with
   `trigger_price` = the stop, for the quantity that filled, `tag`
   daytrader-stop. It is covered by the same yes, and Claude's card still
   asks. Until it is placed there is no stop: place it at once.
3. **The target is not a resting order.** A LIMIT sell at the target next to
   the SL-M would be two separate sells: if both filled, the second would
   open a short. trader-alerts rings at the target instead, then a flatten
   ticket cancels the stop and sells.

## Steps: the entry

1. `ticket.py show`. Only READY tickets go to the user. A ticket that is NOT
   READY or BLOCKED goes back to `/trader-risk`.
2. Show ONE ticket and ask: "Place this order? Reply yes or no." One order
   per question. Never offer "yes to all".
3. Run `ticket.py approve --index N --reply "<the user's reply, word for word>"`.
   If it prints "Not recorded", the reply was not an explicit yes for this
   order (for example "sure", "yes to all", or a yes that names a different
   stock or amount). Ask again. Never turn a reply into a yes yourself.
4. Dry run: stop here and record `--status denied --note "dry run"`. Live:
   only after "Recorded your yes", call `place_order` with exactly the
   arguments the ticket printed. Claude's card appears: Allow once or Deny.
5. Record what happened: `ticket.py result --index N --status placed
   --broker-id <Kite order id> --filled-qty Q --filled-price P` (the fill
   from `get_orders` / `get_trades`), or `--status denied`, or `--status
   failed` with `--note`. A failed order is not retried without a new check
   and a new yes. For a filled bracket entry, `result` prints the SL-M stop
   call: place it now.

## Steps: while it is open, and out by the close

- trader-alerts watches the stop, the target and the flat-by time
  (`alerts.py add --from-plan`). The SL-M order does the stopping.
- When the stop fills, record it: `ticket.py fill --symbol BAJAJ-AUTO --side
  sell --qty 7 --price 10350`.
- At the target, or by `flat_by` (15:15 IST), close what is still open:
  1. Ask Kite what is held: `get_positions` (read only, the day position).
  2. `ticket.py flatten --symbol BAJAJ-AUTO --qty 7` writes a market sell for
     those shares to `trader/orders.json`.
  3. `/trader-risk`. A sell that only closes what the user holds is never
     blocked by the daily limits or the entry window.
  4. `ticket.py show`, then the user's yes for that one order, as above.
  5. FIRST cancel the open SL-M stop: `get_orders` shows it (status TRIGGER
     PENDING, tag daytrader-stop); `cancel_order` with variety regular and its
     order_id (Needs approval). Kite does not link the two: a stop left open
     after the sell would fire later and open a short. Then `place_order`
     with the ticket, then `result`.
- Zerodha squares off open MIS positions itself from about 3:20 PM, and
  charges for it. Being flat by 15:15 avoids that.

## Example: BAJAJ-AUTO, Friday Oct 30 2026 (dry run)

```
ORDER 1 of 1, DRY RUN ("paper": true, nothing is sent), Zerodha Kite, intraday (MIS, squared off by the broker near 3:20 PM)
  BUY 7 BAJAJ-AUTO, market, good for today
  stop-loss 10350.00 (an SL-M sell, placed once the entry fills)
  target 10506.00 (watched by trader-alerts, not a resting order)
  max loss about ₹364 if the stop fills at 10350.00 (it can fill worse in a fast market)
  READY: trader-risk PASS, waiting for your yes
  1. Claude would call place_order (Kite MCP) with exactly:
    {"variety": "regular", "exchange": "NSE", "tradingsymbol": "BAJAJ-AUTO", "transaction_type": "BUY",
     "quantity": 7, "product": "MIS", "order_type": "MARKET", "validity": "DAY", "tag": "daytrader"}
  2. Once the entry fills (get_orders shows COMPLETE), the protective stop, for the quantity that filled:
    {"variety": "regular", "exchange": "NSE", "tradingsymbol": "BAJAJ-AUTO", "transaction_type": "SELL",
     "quantity": 7, "product": "MIS", "order_type": "SL-M", "trigger_price": 10350, "validity": "DAY",
     "tag": "daytrader-stop"}
```

The `why` and the plan stay in the file; they are never sent.

## What it never does

- Never places an order without all three gates, and never two orders on one yes (an entry and its
  own protective stop are one approved bracket).
- Never calls `place_order` while `"paper"` is true.
- Never places orders from a scheduled or background task: nobody is there to say yes.
- Never asks for, reads, stores or repeats a password, TOTP, PIN, API key or access token.
- Never switches `"paper"` to false or `"product"` to anything but what the user set.
- Never places F&O, CNC (delivery), MTF (margin) or GTT orders on its own.
- Never promises a fill price: a market order and an SL-M stop fill at whatever the market gives,
  and a stock locked at a circuit may not fill at all.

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
