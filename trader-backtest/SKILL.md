---
name: trader-backtest
description: >-
  Backtester for the pack's NSE day trade. Replays the exact opening-range
  breakout rule the other skills trade live (15-minute range from 9:15 IST,
  entry on the first 5-minute close above it, stop at the range midpoint on
  NSE's tick grid, 2R target, flat by 15:15) on the last ~60 sessions of real
  Yahoo 5-minute bars for the Nifty 50 or any list, with slippage, whole-share
  sizing, the daily limits trader-risk enforces, and Zerodha's intraday
  charges (brokerage, STT, exchange, SEBI, GST, stamp duty) on every order.
  Prints trades, win rate, average R before and after costs, P&L, costs,
  profit factor, max drawdown and a resampled range for the average, and
  writes trader/backtest.json for trader-goal. Use when the user says
  "backtest", "backtest the strategy", "does this rule make money", "test it
  on past data", "historical performance", "how would it have done", "win
  rate", or before trusting the scanner's setups with money.
argument-hint: "[run | show] [--symbols ...] [--target-r 2] [--stop or-mid|or-low]"
---

# trader-backtest

Every other skill in this pack says "a setup is not a prediction". This one
checks what the setup actually did. It replays the same rule, bar by bar,
on real NSE sessions, takes the trades the account could really have taken,
and charges what a broker really charges. The answer can be "it lost money",
and when it is, say so plainly.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/backtest.py" run                               # Nifty 50, ~60 sessions
python3 "${CLAUDE_SKILL_DIR}/backtest.py" run --symbols "RELIANCE,TCS,M&M"
python3 "${CLAUDE_SKILL_DIR}/backtest.py" run --target-r 1 --stop or-low    # other exits
python3 "${CLAUDE_SKILL_DIR}/backtest.py" run --capital 3000 --leverage 5   # a small MIS account
python3 "${CLAUDE_SKILL_DIR}/backtest.py" run --all-signals                 # every signal (for trader-goal)
python3 "${CLAUDE_SKILL_DIR}/backtest.py" show
```

Other flags: `--universe trader/universe.txt --limit 200`, `--slip-bps 3`,
`--max-loss-per-trade`, `--max-trades-per-day`, `--max-daily-loss`,
`--before YYYY-MM-DD`, `--offline DIR`, `--json`, `--no-write`.

## What it reads and writes

| file / source | what |
| --- | --- |
| `trader/config.json` | budget, max loss per trade, position cap, daily limits, entry cutoff, flat-by, optional `costs` |
| NSE `ind_nifty50list.csv` | the default symbol list |
| Yahoo chart API | 60 days of 5-minute bars per symbol (`SYMBOL.NS`), cached in `trader/cache/` for the day |
| `trader/backtest.json` | settings, summary, per-symbol results and every trade (trader-goal reads it) |

## The rule, exactly as the live skills run it

- Opening range: the 9:15, 9:20 and 9:25 bars. Entry: the first completed
  bar after it to CLOSE above the range high, at that close, no later than
  `no_entries_after` (15:00).
- Stop: the range midpoint (or `--stop or-low`), rounded down onto NSE's
  tick grid; a stop under 0.05 % of the price is skipped, as trader-exit
  refuses it. Target: `--target-r` (2) times the risk, on the grid.
- Out at the stop, the target, or the close of the 15:10 bar (flat by
  15:15). A bar touching both counts as the stop. A bar that opens through
  the stop fills at its open: a gap is never better than the stop.
- Slippage `--slip-bps` (3 basis points) against you on every fill.
- Size: whole shares, the smaller of max loss / risk a share and capital x
  leverage x position cap / entry. Too big for the account: skipped, counted.
- Portfolio (unless `--all-signals`): at most `max_trades_per_day` entries,
  first come first served, and the max losses at the stops of the day's
  entries within `max_daily_loss_inr`, as trader-risk counts them.
- Costs per order (Zerodha intraday equity): brokerage min(₹20, 0.03 %),
  STT 0.025 % on the sell, NSE transaction 0.00297 %, SEBI ₹10 a crore, GST
  18 % on brokerage + transaction + SEBI, stamp duty 0.003 % on the buy.
  Rates change: check zerodha.com/charges and set `costs` in the config.

## Result: Nifty 50, Aug 5 to Oct 30 2026 (60 sessions, run Nov 1 2026)

```
trades          180  (flat by close 30, stop 107, target 43)
win rate        33.9 % after costs
average R       -0.168 before costs, -0.364 after
P&L             -₹5,811 before costs, ₹13,162 costs, -₹18,973 after
profit factor   0.67
max drawdown    ₹26,216 (account ₹100,000 -> ₹81,027)
avg R, 90% range from resampling: -0.520 to -0.206
```

Every variant lost after costs: 1R target -0.41R, 3R -0.37R, stop at the
range low -0.20R, no slippage -0.27R, and all 1,635 signals without limits
-0.37R. On these sessions the plain breakout on large caps had no edge, and
costs (about 0.2R a trade at this size) made it clearly negative.

## Daily setups (`daily`): the scanner's five setups over 5 years

```bash
python3 "${CLAUDE_SKILL_DIR}/backtest.py" daily                        # 5-session swing, delivery costs
python3 "${CLAUDE_SKILL_DIR}/backtest.py" daily --hold day             # next session only, intraday costs
python3 "${CLAUDE_SKILL_DIR}/backtest.py" daily --days 10 --symbols ... # other holds, other stocks
```

The setups come from trader-scanner's own `find_setups` on the same
63-close window its daily scan uses. A setup at a day's close buys the next
open; the stop is `--atr-stop` x ATR(14) under it (1.5 swing, 0.5 day), the
target `--target-r` (2) x the risk, otherwise out at the close of the last
session. One trade per stock at a time. Delivery (CNC) costs for a swing:
STT 0.1 % each side, stamp 0.015 %, NSE and SEBI charges, GST and the ₹15.34
DP charge per sell. The **baseline** takes the same trade on every stock and
day: a setup shows an edge only if it beats the baseline, because five years
of rising large caps make almost any long look fine on its own.

Results, run Nov 1 2026, Nov 2021 to Oct 2026 (avg R after costs, and vs the
baseline):

| setup | Nifty 50, 5-day swing | Nifty 50, next-day | Nifty 50, 10-day | Next 50, 5-day (out of sample) | Next 50, 10-day |
| --- | --- | --- | --- | --- | --- |
| breakout_20d | -0.12 (-0.04) | -0.27 (-0.10) | -0.08 (-0.04) | -0.08 (-0.02) | -0.03 (0.00) |
| bull_flag | -0.05 (+0.03) | -0.16 (+0.01) | 0.00 (+0.05) | -0.08 (-0.02) | -0.01 (+0.02) |
| reclaim_ma20 | -0.07 (+0.01) | -0.19 (-0.02) | -0.02 (+0.02) | -0.06 (+0.01) | -0.04 (-0.01) |
| oversold | -0.02 (+0.06) | -0.09 (+0.07) | 0.00 (+0.05) | **+0.04 (+0.10)** | **+0.07 (+0.11)** |
| oversold_bounce | -0.11 (-0.03) | -0.21 (-0.04) | -0.08 (-0.03) | -0.02 (+0.04) | -0.03 (0.00) |
| baseline | -0.08 | -0.17 | -0.05 | -0.06 | -0.03 |

What it says: no setup made money after costs on the Nifty 50, and the
next-day trades were worst (costs and a tight stop). Only `oversold` (RSI
14 under 30, bought the next open) beat the baseline every time, by 0.05 to
0.11R, and was slightly positive after costs on the Nifty Next 50, which it
had not been tried on. Its 90 % ranges still reach below 0 (about -0.03 to
+0.16R), its years swing (2026 was -0.17R on the Nifty 50), and today's
index lists flatter every long. A candidate to watch with paper tickets, not
a proven edge. Every number here is in R; at a ₹1,000 risk, +0.05R is ₹50 a
trade before tax.

## Reproducible runs, costs and data sources

- `--asof YYYY-MM-DD` replays the data cached on that day (Yahoo caches are
  keyed by date). A past date only reads the cache: it never fetches today's
  data under an old label. Without it, a re-run tomorrow uses a different
  60-day window.
- Costs come from the shared core (`india_quant`, `config/costs/zerodha_nse.json`):
  each trade is charged the rates in force on its own dates (cash intraday at
  the trade date; a swing at its buy and sell dates). Without the core the tool
  falls back to its embedded flat rates and says so in `cost_source`.
- `--source nse --data-root DIR` (on `daily` and `validate`) runs on NSE's
  official end-of-day data, split/bonus-adjusted by the core's data layer, with
  renamed companies stitched (ZOMATO -> ETERNAL, LTI -> LTIM -> LTM). Trades
  whose look-back or holding period touches an unconfirmed price jump are
  removed and counted (`suspect_trades_removed`). The intraday ORB stays on
  Yahoo 5-minute bars (NSE's files are end of day). The Nifty 50 market filter
  still uses Yahoo's `^NSEI`.

## The go-live test (`validate`): the only way to live money

```bash
python3 "${CLAUDE_SKILL_DIR}/backtest.py" validate --setup oversold      # or bull_flag, ..., orb
```

It runs one strategy on two separate groups of stocks (Nifty 50 and Nifty
Next 50) and PASSES only if all hold: at least 300 trades; average R after
costs above 0 on EACH group; beats the buy-anything baseline on each group
(daily setups); the lower end of the 90 % range of the average above 0; the
last 12 months above 0. It writes `trader/validation.json`. trader-risk
refuses every live entry (`"paper": false`) without a PASS for that
strategy from the last 30 days, and without 20 days of dry-run tickets.

Run Nov 1 2026: every strategy FAILED. orb -0.37R / -0.27R; breakout_20d
-0.12 / -0.08; bull_flag -0.05 / -0.08; oversold -0.02 / +0.04 but its
range reaches -0.04 and its last 12 months were -0.10. So live trading
stays off. That is the gate working, not a bug: it keeps money away from a
rule that has not shown an edge. Never weaken the checks to make one pass.

Three swing strategies from published research were fixed in advance in
`research/PREREGISTRATION.md` (committed before testing) and run once each:
`rsi2_trend`, `momentum_12_1` and `high52_trend` (`validate --setup <name>`).
All three FAILED (`research/RESULTS.md`). momentum_12_1 came closest:
+0.14R and +0.07R after costs on the two groups, range clear of zero, but
-0.26R over the last 12 months. It is forward-tracked from 2026-11-02 (`python -m india_quant.live daily`); never try
new variants of these on the same five years.

## Steps

1. Run it before trusting a rule with money, and again when the rule or the
   config changes. Say the symbols, the dates and the number of sessions.
2. Report, in this order: trades, win rate, average R before AND after
   costs, P&L and costs, profit factor, max drawdown, the resampled range.
3. If the range includes or sits below 0, say "no edge shown" plainly. Never
   pick the best variant after the fact and call it the strategy: trying
   many settings on 60 sessions finds luck, not an edge.
4. Hand off: `/trader-goal` uses `--all-signals` output to test a money goal.

## Limits (say them)

- About 60 sessions: Yahoo keeps 5-minute bars that long. A small sample in
  one market phase.
- No news: results days, SEBI orders and block deals are in the bars but not
  filtered out. trader-news `--gate` is a live filter; it cannot be replayed
  from free data, so the live rule can differ from the backtest.
- Bars, not ticks: fills inside a bar are assumed at the stop or target.
- Survivorship: today's Nifty 50 list, applied to the past.

## Safety

- Education and tooling, not financial advice. A backtest describes the past, not the next trade.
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
