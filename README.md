# The Day Trader skill, India edition (NSE)

14 Claude skills for day trading Indian stocks: scan thousands of NSE charts,
track exchange filings and news, time every entry and exit, replay every
outcome before you risk a rupee, and send orders to Zerodha Kite only when
you say yes.

A port of [Jake Schincariol's day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill)
(MIT) from US markets to India. The method, the files each skill hands to the
next, and the "nothing goes through without your yes" rules are the same.
The market underneath is new:

| | US original | this port |
| --- | --- | --- |
| exchange, hours | NYSE / Nasdaq, 9:30-16:00 New York | NSE cash market, 9:15-15:30 IST (UTC+05:30, no daylight saving) |
| holidays | NYSE 2026-2027 | NSE 2026 (circular 212/2025 + Jan 15 election holiday) |
| universe | Nasdaq Trader symbol files | NSE `EQUITY_L.csv`, EQ series only (BE / BZ cannot be day traded) |
| prices | Yahoo `TSLA` | Yahoo `RELIANCE.NS` (symbols stay NSE's own: `M&M`, `BAJAJ-AUTO`) |
| money | $, max loss $50 on $5,000 | ₹, max loss ₹1,000 on ₹1,00,000 |
| prices on orders | cents | NSE tick sizes by price band (₹0.01 to ₹5) |
| news | Yahoo RSS + SEC 8-Ks | Google News (India) + NSE corporate announcements |
| earnings | SEC XBRL | Screener.in quarterly results, Rs crore |
| broker | Alpaca MCP (paper account) | Zerodha Kite MCP (dry run: Kite has no paper account) |
| bracket orders | one Alpaca bracket | entry, then an SL-M stop; target watched by an alert |
| square-off | flat by 15:55 | flat by 15:15 (brokers square off MIS from ~15:20) |
| Pelosi tracker | Congress trade disclosures | **trader-flows**: bulk / block deals, FPI flows, FII / DII positioning, SEBI Reg 29 and insider filings |

Free, MIT, and no API key is required for the basic data workflow. The skill
interfaces can be used without installing the Python package. For the research
environment and offline checks, use Python 3.10 or newer and follow the setup
guide below. Some research checks require NumPy.

For local setup, offline validation and upstream attribution, see [Reproducibility and attribution](docs/REPRODUCIBILITY.md). Optional components have additional dependencies listed in `pyproject.toml`.

## Engineering Contributions and Research Infrastructure

This India-market port builds on the upstream skill interfaces credited above. My recorded contributions include the [offline CI and attribution guide](https://github.com/gargdev07/india-day-trader-skill/commit/2e3adcdb) and [momentum validation reports and experiment status](https://github.com/gargdev07/india-day-trader-skill/commit/b3d66b07). The repository also contains NSE calendar and cost configuration, research modules, risk checks and paper-trading components. See the [source comparison](docs/REPRODUCIBILITY.md) for the scope of the port and the limits of attribution.

```mermaid
flowchart LR
  Data[Market data and calendars] --> Research[Strategy research]
  Research --> Validation[Validation gates]
  Validation --> Risk[Risk checks]
  Risk --> Paper[Paper workflows]
  Validation --> Reports[Research reports]
```

Validation results apply to the documented experiments and assumptions. They do not establish future profitability or authorize live trading.

## Install

As a plugin, from your GitHub copy (in the terminal app):

```
/plugin marketplace add gargdev07/india-day-trader-skill
/plugin install india-day-trader-skill@india-day-trader-skill
```

Or copy the folders, for plain `/trader-scanner` and so on:

```bash
cp -r india-day-trader-skill/trader-* ~/.claude/skills/
```

Project-local instead: copy them into your repo's `.claude/skills/`. In a
plain chat, paste any single `SKILL.md` at the top and it runs as a mode
(without the Python tools).

## The fourteen

| command | job | what it does |
| --- | --- | --- |
| `/trader-scanner` | Chart Scanner | Scans ~2,350 NSE charts for setups: opening-range breakouts, flags, oversold bounces. |
| `/trader-news` | News Monitor | NSE filings and India headlines on every stock you watch, and how far each has moved. |
| `/trader-entry` | Entry Timer | Watches a setup bar by bar and tells you the moment to get in. |
| `/trader-exit` | Exit Planner | Sets your stop and target before you enter, on NSE's tick grid; flat by 15:15. |
| `/trader-timemachine` | Time Machine | Replays the rest of the day 10,000 times from the stock's own bars, plus every past time the setup fired. |
| `/trader-risk` | Risk Manager | Checks every trade against your limits and stops anything over them. |
| `/trader-budget` | Budget Manager | Sizes every position to your budget and your max loss per trade, in rupees. |
| `/trader-broker` | Order Executor | Sends approved orders to Zerodha Kite, a dry run by default, never without your yes. |
| `/trader-alerts` | Price Alerts | Rings when a price, a stop, a target or the opening bell hits; knows NSE hours and holidays. |
| `/trader-analyst` | Earnings Analyst | Reads quarterly results and sums up what changed. |
| `/trader-flows` | Smart-Money Flows | Bulk and block deals, FPI cash flows, FII / DII derivatives positioning, promoter and insider filings. |
| `/trader-backtest` | Backtester | Replays the breakout rule on ~60 real NSE sessions with Zerodha's charges: win rate, R, P&L, drawdown. |
| `/trader-goal` | Goal Planner | "₹3,000, target +₹2,000, max loss ₹800": turns a money goal into rules and gives the backtested odds. |
| `/trader-research` | Research Assistant | Reads the research system's own records: which strategy failed which gate, the tester's validation, forward and paper results. |

## How to use it

Everything lands in a `trader/` folder in your project, and each skill reads
what the last one wrote:

```
backtest + goal: does the rule work, is the goal realistic                      (before any money)
scanner -> news -> entry -> news --gate -> exit -> timemachine -> budget -> risk -> broker   (one trade)
alerts: stop, target, flat by 15:15                                           (while it is open)
news / analyst / flows                                                        (on a schedule)
```

An example with real data: BAJAJ-AUTO, Friday October 30 2026.

1. **`/trader-scanner`** at 10:30 AM IST over ten large caps: 8 usable charts,
   2 closed above their 15-minute opening range. BAJAJ-AUTO: range ₹10,314
   to ₹10,386, the 9:40 bar closed at ₹10,402, 0.15 % over the top.
2. **`/trader-news`**: the stock's NSE filings and the day's India headlines.
   No results date inside the trade.
3. **`/trader-entry`**: at 9:43 it said waiting (the 9:40 bar was still
   forming). At 9:45 it said triggered: the first 5-minute close above the
   range, ₹10,402.
4. **`/trader-exit`**: stop at the range midpoint, ₹10,350 (the stock is over
   ₹10,000, so its tick is ₹1), so ₹52 a share at risk; target 2R, ₹10,506;
   flat by 15:15 either way.
5. **`/trader-timemachine`**: 10,000 replays from BAJAJ-AUTO's own bars over
   59 sessions (seed 19): target first 27.5 %, stop first 63.0 %, neither
   9.5 %. The same rule on those 59 real sessions fired 32 times: 7 target,
   15 stop, 10 neither. Verdict: close to break-even, before costs.
6. **`/trader-budget`** with ₹1,00,000 and a ₹1,000 max loss: the max loss
   allows 19 shares, but the 75 % position cap allows 7 (₹72,814). Max loss
   at the stop: ₹364.
7. **`/trader-risk`**: PASS (8 shares would be blocked: over the ₹80,000 max
   order and the position cap).
8. **`/trader-broker`** shows the ticket and the exact Kite `place_order`
   calls: a MARKET buy of 7 (product MIS), then an SL-M sell at ₹10,350 once it
   fills. You type yes for that order. With `"paper": true` nothing is sent;
   with `"paper": false` Claude calls Kite and its "Allow once / Deny" card
   asks you again.
9. **`/trader-alerts`** rings at the stop, at the target (your cue to close:
   Kite holds no target order) and at 15:15 to square off.

## The tools

```bash
python3 trader-scanner/scan.py universe                                 # ~2,350 NSE EQ stocks
python3 trader-scanner/scan.py daily                                    # pre-market setups
python3 trader-scanner/scan.py orb --at 10:00                           # opening-range breakouts so far
python3 trader-news/news.py --tickers RELIANCE "M&M" --hours 12         # filings, headlines, today's move
python3 trader-entry/entry.py check BAJAJ-AUTO --setup orb              # waiting / triggered / expired
python3 trader-entry/entry.py watch BAJAJ-AUTO --every 30               # bar by bar until it triggers
python3 trader-exit/exit.py plan --stop or-mid --target 2R --write      # -> trader/plan.json
python3 trader-timemachine/timemachine.py run --until 15:15 --write     # 10,000 replays + the history
python3 trader-budget/size.py --write                                   # -> trader/orders.json
python3 trader-risk/check.py                                            # PASS / BLOCK per order
python3 trader-broker/ticket.py show                                    # the tickets and the Kite calls
python3 trader-alerts/alerts.py add --from-plan                         # stop, target, flat by 15:15
python3 trader-alerts/alerts.py check                                   # rings what hit, once
python3 trader-analyst/facts.py RELIANCE TCS                            # quarters, growth, EPS
python3 trader-flows/flows.py deals                                     # bulk and block deals
python3 trader-flows/flows.py fii                                       # FPI cash + FII/DII positioning
python3 trader-news/news.py --gate --tickers BAJAJ-AUTO                # trusted sources only: CLEAR / CAUTION / BLOCK
python3 trader-backtest/backtest.py run                                # the rule on the Nifty 50, ~60 sessions
python3 trader-goal/goal.py backtest --capital 3000 --target 2000 --max-loss 800
```

On Windows use `python` instead of `python3`. Quote symbols with `&`.

```bash
python3 -m unittest discover -s tests -v
```

## INDIA QUANT (in progress)

The pack is being extended into a quantitative research and **paper-trading**
system. Plan and status: `docs/ARCHITECTURE_AND_ROADMAP.md`; audit:
`docs/INITIAL_REPOSITORY_AUDIT.md`; market rules with sources:
`docs/INDIAN_MARKET_MICROSTRUCTURE.md`. Shared core in `india_quant/`
(live-trading lock, NSE calendar, effective-dated cost engine), dated rules in
`config/`.

Install the core once, from the repository, so every skill (including the
copies in `~/.claude/skills`) uses the shared calendar and dated costs:

```bash
pip install -e .
```

Without it the skills still run on their embedded copies and say so.

Strategies (`docs/STRATEGIES.md`) are versioned definitions with locked
fingerprints. The research engine (`docs/VALIDATION_PROTOCOL.md`) judges them
by a protocol frozen before any run: a development period, validation
(bootstrap, stressed costs, walk-forward, sensitivity, PBO), and a holdout that
each strategy version may use once. Every run is in `research/experiments.jsonl`
(hash-chained); the standings are in `research/LEADERBOARD.md`. Index futures
are covered in `docs/FUTURES.md`, index options in `docs/OPTIONS.md`. So far no
strategy has passed validation (`research/PHASE3_RESULTS.md`,
`research/PHASE4_RESULTS.md`, `research/PHASE5_RESULTS.md`,
`research/GAP_RESEARCH_RESULTS.md`); fuller metrics are in `research/METRICS.md`. The paper broker and
risk engine are in `docs/PAPER_BROKER.md`.

**Live trading is disabled in code** (`LIVE_TRADING_ENABLED = False` in
`india_quant/safety.py`, trader-risk and trader-broker). With it off,
`"paper": false` is refused outright; the go-live gate below stays in the code
for a future, separately reviewed stage.

## Going live safely: the gate

Real money is off until a strategy earns it. Three locks, all enforced by
`/trader-risk`, none of which Claude can switch off for you:

1. **Dry run first.** `"paper": true` is the default: nothing reaches Kite.
2. **20 days of practice.** Live entries are refused until the broker log
   holds 20 days of dry-run tickets (`min_paper_sessions`).
3. **A passed go-live test.** `backtest.py validate --setup <strategy>` must
   PASS within the last 30 days: positive after costs on both the Nifty 50
   and the Nifty Next 50, better than buying anything, positive over the
   last 12 months, and statistically clear of zero.

Plus the limits on every trade: a stop on every entry, ₹1,000 max loss a
trade, ₹3,000 a day, 3 trades a day, the trusted-news check, your yes for
each order and Claude's Allow once card. Exits are never blocked.

As of Nov 1 2026 **no strategy in the pack passes**, so live trading stays
locked. That includes three swing strategies from published research,
fixed in advance (`research/PREREGISTRATION.md`) and tested once each
(`research/RESULTS.md`): monthly momentum came closest but lost over the
last 12 months. To change that, find a rule that passes honestly; never loosen the
test to fit a rule.

## What the backtests say (Nov 1 2026)

Read this before trading the pack with money.

- **The rule.** `/trader-backtest` on the Nifty 50, Aug 5 to Oct 30 2026 (60
  sessions): 180 trades, 33.9 % winners, average -0.17R before costs and
  -0.36R after; -₹18,973 on ₹1,00,000, with ₹13,162 of it charges. Every
  variant tried (1R or 3R targets, a wider stop, no slippage, all 1,635
  signals) lost after costs. No edge was shown.
- **The ₹3,000 goal.** `/trader-goal` with ₹3,000, target +₹2,000, max loss
  ₹800: a trade on ₹3,000 can only risk about ₹16, charges take about 0.2R a
  trade, and of 10,000 simulated accounts 0.0 % reached the target within a
  year (64.8 % hit the max loss). With 5x intraday leverage: 0.3 % and 91.0 %.
- **The scanner's daily setups.** `/trader-backtest daily`, Nov 2021 to Oct
  2026, about 18,000 Nifty 50 trades: no setup made money after costs as a
  5-day swing, a 10-day swing or a next-day trade. Only `oversold` (RSI
  under 30) beat a buy-anything baseline every time (+0.05 to +0.11R), and it
  was slightly positive after costs (+0.04 to +0.07R) on the Nifty Next 50,
  where it had not been tried. Its ranges still include zero: a candidate,
  not an edge.
- **The news gate** is live only and could not be backtested.

These are 60 sessions of one market phase: not proof that the rule can
never work, and certainly not proof that it does. The tools are there to
test a better rule the same way before any money goes in.

## Data sources

All public, free, and fetched politely (one request at a time, with pauses):

- Yahoo Finance chart and spark endpoints (unofficial, can lag): bars and quotes, `SYMBOL.NS`.
- NSE archives (`nsearchives.nseindia.com`): the equity list, bulk and block
  deals, participant-wise open interest, and the announcements, Reg 29 and
  insider-trading RSS feeds.
- NSDL (`fpi.nsdl.co.in`): daily FPI investment.
- Google News RSS (India edition): headlines, for personal reading.
- Screener.in company pages (allowed by its robots.txt): quarterly results.

NSE's own `/api` endpoints (live quotes, provisional FII/DII cash, the full
insider database) sit behind a bot check. This pack does not try to get
around it.

## Fine print

**Not financial advice.** This is software that reads public data and does
arithmetic. It does not know your situation and it cannot see the future.
Most people who day trade lose money: SEBI's study of FY23 found about 7 in
10 individual intraday traders in the equity cash market lost money. You can
lose money. Decide for yourself, and talk to a SEBI-registered adviser if you
need advice.

**No trade goes through until you say yes.** Only `/trader-broker` can lead to
an order, and only after `/trader-risk` passes that exact order and you type
yes for it in the chat. Set Kite's `place_order`, `modify_order` and
`cancel_order` to "Needs approval" in Claude, never "Always allow", so
Claude's own "Allow once / Deny" card is a second check. No F&O, margin
(MTF), short selling or leverage unless you turn them on.

**Dry run first.** Kite has no paper account, so `"paper": true` (the
default in `config.example.json`) means nothing is sent at all: the tickets
show exactly what would be. Log in to Kite on Zerodha's own page through the
connector's `login` tool; never put a password, TOTP, API key or token in
the chat.

**Kite has no intraday bracket order.** The stop is a separate SL-M order
placed after the entry fills, and the target is an alert, not an order.
Between the fill and the stop there is a moment with no stop: place it at
once. When you close at the target, cancel the stop first, or it can fire
later and open a short.

**The Time Machine is a simulation, not a prediction.** It is built from the
stock's own last 60 days of 5-minute bars. The future can do things those 60
days never did: a results announcement, a SEBI order, a circuit, a block
deal. Treat its odds as a reality check, never as a promise. Its R does not
include costs.

**A stop is a plan, not a guarantee.** In a fast market, across a gap, or at a
lower circuit, a stop can fill well past its price or not at all. The max
loss shown is the loss at the stop price.

**Costs.** Every intraday round trip pays brokerage, STT on the sell side,
exchange and SEBI charges, GST and stamp duty. On a small risk per share
they matter. Check your broker's calculator.

**The data is free and unofficial.** Yahoo's endpoint is not an official API:
it can lag, change or rate-limit you. Check anything that matters against
Kite before you act on it. The 2026 holiday list is in the tools; add NSE's
2027 circular when it is out.

**Taxes.** In India, intraday equity profits are generally treated as
speculative business income, taxed at your slab rate, and losses can only
be set off against speculative income. Nothing here is tax advice: ask a
chartered accountant.

## Files

```
trader-scanner/     SKILL.md, scan.py
trader-news/        SKILL.md, news.py
trader-entry/       SKILL.md, entry.py
trader-exit/        SKILL.md, exit.py
trader-timemachine/ SKILL.md, timemachine.py
trader-risk/        SKILL.md, check.py
trader-budget/      SKILL.md, size.py, config.example.json, targets.example.json
trader-broker/      SKILL.md, ticket.py, claude_desktop_config.example.json
trader-alerts/      SKILL.md, alerts.py, alerts.example.json
trader-analyst/     SKILL.md, facts.py, metrics.example.json
trader-flows/       SKILL.md, flows.py
trader-backtest/    SKILL.md, backtest.py
trader-goal/        SKILL.md, goal.py
trader-research/    SKILL.md, research.py
tests/              unittest suite + offline fixtures
```

MIT. Original by [Jake Schincariol](https://opusjake.ai); India port by gargdev07.

## Daily operation (research system)

```
python -m india_quant.live daily --root ../qdata          # fetch NSE EOD data, forward tracker, paper run, report
python -m india_quant.ops dashboard --port 8765           # primary operations terminal: http://127.0.0.1:8765
streamlit run dashboard/app.py -- --root ../qdata          # optional legacy research viewer: http://127.0.0.1:8501
```

The primary INDIA QUANT operations terminal opens on the Command desk. It uses recorded market candles, an index watchlist, current release blockers, monthly paper candidates, session and paper-book activity, and actual system status. Strategy Centre lists every registered version and runtime candidate; select any strategy card (or table row) to inspect exact Python implementation, parameters and rules, full experiment history, exact-version evidence, gate results, developmental comparisons, and paper activity. Release readiness also summarizes current-engine failure causes. No fictional execution, order-flow or market data are displayed. The older Streamlit viewer is optional and is not a release authority. Keep the terminal local; live execution remains locked. The dashboard kill switch controls the three original paper engines only, not the isolated monthly shadow coordinator. Its separate monthly entry control pauses only new simulated BUY orders and preserves exits and accounting.

Status: `WORK_PROGRESS.md` (gates), `STRATEGY_STATUS.md`, `BACKTEST_VALIDATION.md`, `PAPER_TRADING_STATUS.md`. Live trading is disabled.
