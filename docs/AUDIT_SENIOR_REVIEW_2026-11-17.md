# INDIA QUANT: an outside review (17 Nov 2026)

This review takes the view of an experienced systematic trader who has never seen the project. It asks one question:
**will this make money, and if not, why not?**

## What was read

| Area | Coverage |
|---|---|
| Strategy library | Line by line: `india_quant/strategy/library.py`, `base.py` |
| Backtest engines | Line by line: `india_quant/strategy/sim.py`, `india_quant/intraday/research.py` |
| Metrics | Line by line: `india_quant/research/stats.py` (metrics part) |
| Configuration | Costs, risk, execution, engine, intraday, news and forward configs; the research protocol, v21 |
| Paper broker | The fill model (`paper/matching.py`) and the broker's structure |
| Other code | The news classifier, the live-trading lock, the Kotak login |
| Results on record | `STRATEGY_STATUS.md`, `GAP_RESEARCH_RESULTS.md`, `INTRADAY_KOTAK_BACKTEST_2026-11-16.md`, `NEWS_BACKTEST_COMPARISON.md`, the gap_and_go pre-registration |
| Not read line by line | About 60 % of the 26,600 lines (dashboard, supervisor, recorder internals, demos) and the 53 test files. Those are plumbing; nothing in them changes the conclusions below. |

## The verdict in one paragraph

**The project is not worthless.** Its research discipline is better than that of most retail systems, and better
than some professional desks:
- rules are pre-registered;
- a holdout is locked;
- look-ahead and survivorship are audited;
- costs are dated;
- results are recorded in a hash chain.

That part is genuinely valuable.

**But the project is pointed at the wrong target and scored with the wrong scoreboard.** About 90 % of the effort
went into infrastructure: brokers, ledgers, supervisors, dashboards, recorders, news plumbing and 1,098 tests. About
10 % went into finding an edge. Most of the ideas tested were 1990s chart patterns that are published, crowded and
retail-dominated. Those failed, as expected. The two families that do show an edge in the data were then rejected
by a gate that cannot tell "overfit" from "robust", and they are not run the way they would be traded:
- cross-sectional momentum;
- 52-week-high trend.

Nobody has yet answered the question that matters: what is the rupee CAGR and drawdown of a ₹1 lakh account,
compared with buying the Nifty?

**The live failures of 16 and 17 November were engineering failures, not the cause of the problem.** Even a
flawless engine would be paper-trading strategies that have already lost over more than 12,000 backtest trades each.

---

## Part 1: what is wrong, in order of importance

### 1. There is no portfolio-level backtest. Every result is "average R per trade".

`strategy/sim.py` sizes every trade against the full ₹1,00,000 budget (`size_and_cost`), with no limit on how many
trades are open at once:
- a per-stock strategy can hold 50 overlapping positions across 200 stocks;
- a 10-stock monthly portfolio is ten independent ₹75,000 positions, which is ₹7.5 lakh on ₹1 lakh.

`stats.performance` then sums R by month. Searching the code for CAGR, equity curve, benchmark or Nifty buy-and-hold
finds nothing.

**Why it matters:**
- +0.15 R per trade can be a fine business or a useless one, depending on capital use, concurrency, how long the
  money is tied up, and what the index did over the same period.
- None of the 38 strategies has a ₹ equity curve on ₹1 lakh, so nobody can say whether any of them beats a Nifty
  ETF.
- Professionals judge a strategy on rupee returns, drawdown and Sharpe against a benchmark. R per trade is a
  diagnostic.

**Fix:** a capital-constrained portfolio simulator. It should:
- hold one cash balance;
- fill orders in time order;
- enforce the live risk limits (below);
- produce daily equity, CAGR, maximum drawdown, Sharpe and Sortino, and turnover;
- compare all of that with the Nifty 50 TRI, or NIFTYBEES held over the same days.

Re-score everything on that.

### 2. The backtest and the live engine size and limit positions differently

| | Backtest (`protocol.json` execution, `sim.py`) | Live daily engine (`engine.json` risk, `limits.json`) |
|---|---|---|
| Risk per trade | ₹1,000 (1 %) | 0.5 % (`sizing_risk_pct`) |
| Position cap | 75 % of capital | 20 % of capital |
| Largest order | none | ₹50,000 |
| Open positions | unlimited | 5 |
| Total open risk | unlimited | 3 % (so only 3 trades at 1 % each) |

A 10-stock momentum portfolio, which is the strategy that backtests best, **cannot be held by the live engine**. It
would be cut to 3 to 5 names, in whatever order the orders happen to arrive. The live results would then measure a
different strategy from the one that was tested.

**Fix:** one sizing and limits file, read by both the backtest and the live engine. Item 1's simulator enforces it.

### 3. The strategy ideas have weak priors, and the data confirmed it

Of the 38 registered strategies:
- **About 20 are textbook chart and indicator rules:** ORB, VWAP reclaim, RSI(2), NR7, bull flag, 20-day breakout,
  reclaiming the 20-day average, oversold, gap-and-go.
  - They are in every retail course and every Indian broker's screener.
  - On liquid NSE stocks after costs, the prior that any of them has an edge is close to zero.
  - The results agree. On 2 years of Kotak 5-minute bars, the intraday ones lose with their whole 90 % range below
    zero, over 1,400 to 12,000 trades each:

    | Strategy | Avg net R |
    |---|---|
    | intraday_orb | −0.097 |
    | orb_15m | −0.179 |
    | vwap_reclaim | −0.157 |
    | intraday_vwap_reclaim | −0.160 |
    | intraday_orb_volume | −0.073 |
    | intraday_mean_reversion | −0.517 |

  - They also lose **before costs**. This is not a cost problem: there is no signal.
  - SEBI's own studies point the same way: about 7 in 10 retail intraday cash traders lost money in FY23, and about 9 in
    10 individual F&O traders lost money in FY24. Most of them were using exactly these rules.
- **All are long-only.** There is no short side and nothing market-neutral. Every "edge" is partly the 2020–2025 bull
  market, which the project itself notes (fut_vol_breakout makes all its money on the long side).
- **The cash market can be shorted only intraday, and futures were not used for it.** Stock futures were never used
  as the short side.
- **None of these was ever tried:**
  - event-driven ideas, such as post-results drift on NSE results filings, even though the project already ingests
    those filings;
  - index inclusion and exclusion;
  - flow signals such as FII/DII figures, delivery % and bulk deals, although the `trader-flows` skill already
    fetches them.

**Fix:**
- Retire the intraday chart-pattern family. Keep it only as a plumbing test.
- Point the research at structural, documented edges that fit end-of-day data and ₹1 to ₹10 lakh:
  - cross-sectional momentum, held as a portfolio (item 4);
  - post-earnings drift from the NSE results filings;
  - low-volatility and quality tilts;
  - optionally, a pairs or long-short leg in stock futures once capital allows.

### 4. The only real edge in the data was handicapped, then rejected on a technicality

The project's own news-comparison baseline (`docs/NEWS_BACKTEST_COMPARISON.md`, development period, net of costs):

| Strategy | Avg net R | Profit factor | Monthly Sharpe |
|---|---|---|---|
| momentum_12_1 | +0.18 | 1.50 | 1.14 |
| lowvol_momentum | +0.16 | 1.48 | 1.05 |
| high52_trend | +0.13 | 1.36 | 1.02 |
| residual_momentum | +0.12 | 1.40 | 0.87 |
| frog_in_pan | +0.12 | 1.32 | 0.74 |

Five variants of one idea all point the same way. Momentum is among the best-documented anomalies in finance, and it
works in India: NSE publishes and licenses a Nifty200 Momentum 30 index. Then:

- **They were run as stop-loss trades, not as a factor portfolio.** Each pick gets a 3×ATR stop and an R-based size.
  That changes the strategy:
  - it sells winners' pullbacks;
  - it sizes the most volatile names smallest, which is the opposite of how the published factor is built.
- **The Nifty-above-its-200-day filter keeps the strategy out for long stretches.** That was decided before testing,
  which is fine, but it was never tested as a separate variant.
- **They are rejected on PBO.** lowvol_momentum passed every other validation check:
  - bootstrap lower bound +0.087 R;
  - +0.147 R with costs doubled;
  - walk-forward out-of-sample +0.094 R;
  - every grid neighbour positive;
  - both halves of the universe positive.

  Its PBO was 0.47 against a 0.30 limit.
- **PBO is the wrong tool for a grid where every variant is positive.** It measures how often the in-sample best
  variant falls below the median variant out of sample. With nine near-identical, all-positive variants, the ranking
  is close to random, so PBO sits near 0.5 even when the effect is real. The project noticed this itself in
  `GAP_RESEARCH_RESULTS.md` ("the check speaks to choosing between variants more than to whether any effect exists"),
  and the gate stayed.
- **momentum_12_1 and high52_trend are on the `reference_only` list,** so they can never be approved, whatever they
  show.

**Fix:** pre-register a v2 for the momentum family:
- built as a portfolio: N names, equal weight or inverse-volatility, monthly rebalance;
- no per-name ATR stop; the regime filter becomes a tested variant;
- sized under the real live limits;
- scored by item 1's simulator against the Nifty 200 or Nifty200 Momentum 30;
- with a gate suited to a factor with a strong prior: a deflated Sharpe ratio that counts **every** trial run so far
  (roughly 40 strategies times their grids), plus the untouched Nov 2025 – Oct 2026 holdout.

This is the single most likely path to a deployable strategy in this repository.

### 5. The gates are calibrated to reject everything

A strategy must pass every one of these:
- the development gates;
- eight validation checks, including PBO ≤ 0.30, 70 % of the grid positive, both universe halves, without the top 5
  stocks, the bootstrap lower 5 % bound above zero, and at least 3 of 5 positive walk-forward folds;
- then the holdout.

Each check is defensible on its own. Together, a true but modest edge (Sharpe around 0.8) passes them all only rarely.
The false-negative rate was never measured. The process guards hard against fooling yourself, and it is blind to
throwing away the one good idea.

**Fix:** run the gate stack on synthetic data with a known, planted edge (`research/synthetic.py` exists) and measure
how often a real Sharpe 0.7 to 1.0 edge passes. Calibrate the gates so they keep out noise without killing everything.
Write the result into the protocol as v22, before any new run.

### 6. Paper trading the intraday strategies cannot teach you anything about edge

The main book runs:
- intraday_orb, intraday_orb_volume and intraday_vwap_reclaim (all negative over 2 years);
- intraday_test_breakout, a plumbing test strategy that is enabled in `config/intraday/intraday.json`.

The activation gate refuses all of them, correctly, so the main book never trades. The shadow books trade them. A day of
5 trades and ±₹100 is pure noise next to a 12,000-trade backtest.

Live paper trading is useful for one thing: **measuring the gap between the backtest and reality.** That means slippage,
missed fills, latency and data differences, measured on the same day's bars. That number is what tells you whether a
backtest edge survives.

**Fix:**
- Make "backtest-to-live parity" the daily report: the same rules on the recorded day's bars, compared fill by fill
  with what the paper book did.
- Stop judging days by P&L.

### 7. Two intraday simulators disagree with each other

| | `strategy/sim.py` `run_intraday` (registry path) | `intraday/research.py` `simulate_day` (Kotak backtest path) |
|---|---|---|
| Entry | the signal bar's **close** | the **next** bar's open |
| Exit | flat at the 15:15 bar's close | time exit at the 15:10 bar's open |
| Previous close (gap_and_go) | the last 5-minute bar's close (`run_intraday_strategy`) | NSE's official close (`close_raw`) |

The official close is a closing-auction price since 3 Aug 2026. The live shadow book uses the official close, so the
two paths compute different gaps.

`simulate_day` also takes **no slippage on target exits** (`max(b["o"], target)`), while it does take slippage on stop
and time exits. This is a small optimistic bias.

**Fix:**
- One simulator, the one the live runtime mirrors. Delete or redirect the other.
- Apply slippage to every exit.

### 8. F&O cannot be traded on this account

- **Futures:** one NIFTY lot is about ₹16 lakh notional and needs roughly ₹1.5 to 2.5 lakh of margin, more than the
  whole ₹1 lakh account. `limits.json` caps futures notional at 100 % of capital, so the paper broker would refuse it
  anyway. The F&O forward tracker runs "1 lot" outside any capital constraint.
- **Option buying:** lost money in every rule tested (−0.14 to −0.26 R).
- **Option selling:** the condor made money before charges and lost after them.
- **Costs:** STT went up again on 1 Apr 2026 (futures 0.05 %, options 0.15 % on the sell side), which makes all of
  this harder.

**Fix:**
- Keep the F&O forward record as research.
- Do not plan F&O deployment until the account is at least 3 times the margin of one hedged position.
- Measure F&O in R, never in rupees next to ₹1 lakh. Tonight's warning label did this.

### 9. Costs use Zerodha's schedule, but the broker is Kotak Neo

`config/costs/zerodha_nse.json` is the only schedule. Statutory charges are the same at every broker: STT, exchange
fees, SEBI fees, stamp duty and GST. Brokerage, DP charges and plan-based pricing differ by broker and plan.

**Fix:** add a `kotak_neo` schedule from Kotak's published tariff for the user's plan, and verify it against one real
contract note.

### 10. The news intelligence is a veto, and its measured effect is about zero

- `news/classify.py` is a deterministic regex classifier over NSE announcements, RBI and SEBI RSS feeds, polled every
  60 seconds or more.
- It can only refuse new entries. That is a sensible design for a risk control.
- The project's own A/B test (`NEWS_BACKTEST_COMPARISON.md`):
  - it moved expectancy by more than one standard error in 1 of 17 strategies;
  - in 16 it made no measurable difference.
- **It cannot be an alpha source in this form.** Headline speed is won in milliseconds by firms with exchange feeds,
  and an RSS poller is minutes behind.

**What "smart news" can realistically be at retail scale:** slow, structured, underreacted events, traded over days,
not seconds:
- post-results drift, using the results filing plus the price reaction on the day;
- order wins relative to market cap;
- promoter buying (SAST/PIT filings);
- block deals.

All of these are in data the project already fetches.

**Fix:** pre-register one event-driven strategy on NSE filings, with a point-in-time archive of first-seen times.

### 11. Operations: a laptop is not a trading server

The following failures came from the environment, not from the strategy logic:
- lid-close standby;
- battery-drain sleep;
- Windows file-lock errors (WinError 5 and 32);
- Git Bash path mangling;
- processes dying silently.

A single process recorded the feed **and** ran the book, so one file error stopped the main book (fixed tonight with the
follower, but only as a recovery path).

**Fix:**
- Run the recorder, the books and the supervisor on an always-on Linux VM in Mumbai (AWS ap-south-1 or similar), under
  systemd.
- The recorder only writes journals; every book is always a journal follower.

This also meets SEBI's retail-algo framework, which ties broker-API algo access to registered static IPs and algo
IDs. **Check the current requirements and deadlines with Kotak** before any live order path is built.

### 12. Scope creep: the system is too big for what it trades

| Measure | Size |
|---|---|
| Python | 26,600 lines |
| Tests | 1,098 |
| Status documents | about 30 |
| Skill packs | 14 |
| Commits | 80, in 17 days |

Built in that time:
- a dashboard;
- a supervisor;
- three paper books;
- news services;
- a Kotak recorder;
- a ledger hash chain.

None of this has a strategy worth running yet. Every component is another thing that can fail at 09:02 on a trading
day, and they did. A professional shop builds the research loop first. The execution stack comes after something
passes, and is sized to that strategy.

**Fix:**
- Freeze infrastructure. No new subsystems until a strategy passes the holdout.
- Spend the next weeks on items 1, 4 and 5.

### Smaller defects found while reading

| # | Where | What |
|---|---|---|
| a | `strategy/sim.py` `size_and_cost` | No portfolio cash or concurrency (item 1) |
| b | `intraday/research.py` `simulate_day` | Target exit without slippage (item 7) |
| c | `strategy/sim.py` `run_intraday_strategy` | `prev_close` is the last 5-minute close, not the official close (item 7) |
| d | `config/intraday/intraday.json` | `intraday_test_breakout` (qty 20, MARKET) is enabled in the production config |
| e | `config/engine/engine.json` `exits.default` | A 5 % stop and a 20-session hold are the fallback for any strategy without its own exit spec. intraday_orb fell into this on 17 Nov. A missing exit spec should be refused, not defaulted. |
| f | `config/paper/execution.json` | One modelled half-spread (5 bps) for every cash stock. Fine for the top 50; optimistic for ranks 150–200 of liquid200. Scale it by traded value. |
| g | `config/live/forward.json` | `opt_bull_put_spread` and `opt_bull_put_spread@1` both listed: a duplicate key form |
| h | `config/costs/zerodha_nse.json` | Wrong broker (item 9) |

---

## Part 2: what is genuinely good, and should be kept

- **Pre-registration, a locked protocol, hash-chained experiment records and an untouched holdout.** This is rare and
  valuable. Do not weaken it; recalibrate it (item 5).
- **Point-in-time universe, survivorship handling, split and bonus adjustment, and the BE/BZ exit series.** These are
  correct, and most retail backtests get them wrong.
- **Dated, sourced cost rules,** including the 2024 and 2026 STT changes.
- **Conservative fills in the backtest and in the paper broker:**
  - a bar touching both stop and target counts as the stop;
  - a gap fills at the open;
  - an order needs a fresh quote and known liquidity;
  - a resting limit fills only when price trades through it.
- **The look-ahead audit** (causality.py), including the price-scale invariance test that caught the split-adjusted
  minimum-price leak.
- **Safety:**
  - live trading is locked in code;
  - secrets are scrubbed from errors;
  - risk limits never block an exit.
- **Honesty in the reports.** Every rejected strategy says why, and nothing is presented as more than it is.

---

## Part 3: realistic expectations

"The most profitable strategies humankind has ever seen" is not a target a system can be built against. Firms with
the very best long-term records employ hundreds of researchers, buy tick-level data from many venues and pay for
colocation. A ₹1 lakh account using end-of-day bhavcopies and a retail API competes on different ground. Its
advantages are being small, being patient, and having the discipline this project already has.

A realistic and very good outcome for this system:
- a portfolio strategy that beats the Nifty 50 TRI by a few percent a year after costs and taxes;
- with a smaller maximum drawdown;
- a net Sharpe of 0.8 to 1.2;
- shown on the holdout, then on 6 to 12 months of forward paper trading, and only then traded with small real money.

That is what most professionals would be proud of.

---

## Part 4: the plan, in order

| # | Step | Done when |
|---|---|---|
| 1 | Portfolio simulator: one cash balance, live limits, daily ₹ equity, CAGR, MaxDD, Sharpe, benchmark | Every recorded strategy re-scored in ₹ on ₹1 lakh against the Nifty 50 TRI |
| 2 | One sizing and limits source for the backtest and the live engine | The backtest and the engine read the same file; a test fails if they differ |
| 3 | Measure the gates' false-negative rate on synthetic planted edges; protocol v22 with a deflated Sharpe ratio counting all trials | A written v22, committed before any new run |
| 4 | Pre-register momentum v2 as a portfolio (no ATR stops, regime filter as a variant), then run development → validation → holdout | One verdict, recorded |
| 5 | Pre-register one event-driven strategy on NSE results filings (post-results drift) | One verdict, recorded |
| 6 | One intraday simulator; slippage on every exit; official-close previous close everywhere; retire the losing intraday chart family from the books | One code path; the books run only gap_and_go's confirmatory test |
| 7 | Kotak Neo cost schedule, checked against a real contract note | Costs reconcile to the rupee |
| 8 | Move the live stack to an always-on Mumbai VM; the recorder only writes, every book follows | Survives lid, sleep and a book crash without losing a candle |
| 9 | The daily report becomes backtest-to-live parity, not P&L | Slippage and missed fills measured per trade |
| 10 | Only after a strategy passes the holdout and 3+ months of parity: a SEBI-compliant live path with tiny real size | Not before |

Steps 1 to 5 are research and can run while the market is open. They touch no live process.

---

## Errata (added 17 Nov 2026, after a re-check)

The text above is kept as written. A re-check against the code, the experiment records, the Kotak data on disk and
outside sources (`docs/FIX_PLAN_2026-11-17.md`, Part A) found these mistakes and gaps:

1. **"The untouched Nov 2025 – Oct 2026 holdout" is wrong for options.** `research/experiments.jsonl` records E00326
   (`holdout_opened`) and E00327 (`holdout`) for opt_bull_put_spread@2, which failed (8 trades against a minimum of 15).
   The options holdout is spent. No recorded run has read the cash or futures holdout.
2. **"2 years of Kotak 5-minute bars" is out of date.** `market_history/kotak/5min` holds 261 symbols, and 219 of them go
   back to 22 Nov 2021. gap_and_go's time-unseen Sample A (before 15 Nov 2024) is available.
3. **"They also lose before costs" is not exact for one strategy.** intraday_orb_volume is +0.004 R gross, which is about
   zero, not negative. The other five intraday strategies are negative before costs.
4. **"Most of them were using exactly these rules" is unsupported.** SEBI's studies do not say which rules traders used.
   The sentence is withdrawn.
5. **Smaller defect (d) is overstated.** intraday_test_breakout trades only TESTCO and TESTTHIN, and only while
   `allow_test_strategy` is true (`engine/activation.py`). It cannot trade a real symbol: housekeeping, not a defect.
6. **Item 1 is slightly overstated.** `stats.performance` already reports drawdown, Sharpe and exposure in R. What is
   missing is the same in rupees on one shared capital, plus a benchmark.
7. **"About 90 % infrastructure" and "50 overlapping positions" are estimates, not measurements.**
8. **Item 9 understated the cost problem.** Kotak Neo's Trade Free plan charges ₹0 brokerage on orders placed through the
   Trade API. Through the app it charges: intraday ₹10 or 0.05 % (the lower); delivery 0.20 % an order; F&O ₹10 an
   order. The order channel changes a strategy's costs; the Zerodha schedule fits neither channel.
9. **Missed: SEBI's retail-algo rules,** in full force since 1 Apr 2026. Algo market orders become limit orders with a
   protection price, and API access needs a whitelisted static IP. The paper broker still fills true market orders.
10. **Missed: Kotak Neo's own Backtesting tool.** It tests options structures only, on Nifty and Bank Nifty, on the web
    platform. It cannot test the equity or intraday strategies; it can cross-check option results.
11. **Missed: a conflict on bracket and cover orders.** `docs/KOTAK_API_CAPABILITIES.md` says they were discontinued on
    1 Apr 2026, but Kotak's API page still lists them. To be checked before any live path relies on them.
12. **Open: the closing-auction timing** may change from 7 Dec 2026 (a Kotak Neo item announces a 10-minute session).
    To be checked against NSE's circular before then.
