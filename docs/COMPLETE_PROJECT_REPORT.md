# INDIA QUANT: the complete project report

**As of 24 November 2026.** Everything built, tested, measured and decided, from the first commit (1 Nov 2026) to the pause
(24 Nov 2026). It is written so that someone who has never seen the project can understand what it is, how every number
was calculated, what was found, what is finished, what is not, and what it would take to go further.

**Status in one paragraph.** INDIA QUANT is a research and **paper-trading** system for the Indian stock market (NSE).
It downloads official exchange data, tests trading strategies under rules fixed in advance, and runs the survivors on
live Kotak Neo market data with simulated orders. **No real order has ever been sent, and the code cannot send one:**
`LIVE_TRADING_ENABLED = False`, and the code has nothing that could send an order to a broker. 51 strategy versions are registered; 48 of them, in 39 families, were tested (313 trials in all).
**None is approved for real money.** Three momentum strategies passed every backtest stage and are waiting on a forward
paper test. On 24 Nov 2026 the owner paused everything: the four scheduled tasks are disabled and no process runs.

Nothing in this report is investment advice. It describes software and the results it produced.

---

## Contents

1. [What the project is](#1-what-the-project-is)
2. [Words and units used everywhere](#2-words-and-units-used-everywhere)
3. [Timeline, day by day](#3-timeline-day-by-day)
4. [Part one: the 14 Claude skills (the original pack)](#4-part-one-the-14-claude-skills)
5. [Part two: the INDIA QUANT system, architecture](#5-part-two-the-india-quant-system-architecture)
6. [Data: where every number comes from](#6-data-where-every-number-comes-from)
7. [Costs: how every rupee of charges is calculated](#7-costs-how-every-rupee-of-charges-is-calculated)
8. [Execution model: how a simulated fill is priced](#8-execution-model-how-a-simulated-fill-is-priced)
9. [Sizing and risk limits](#9-sizing-and-risk-limits)
10. [The validation protocol: how a strategy is judged](#10-the-validation-protocol-how-a-strategy-is-judged)
11. [Testing the tester (validations 1 to 9, gate calibration)](#11-testing-the-tester)
12. [Every strategy and its verdict](#12-every-strategy-and-its-verdict)
13. [Momentum v2: the three survivors](#13-momentum-v2-the-three-survivors)
14. [Intraday research on Kotak 5-minute bars](#14-intraday-research-on-kotak-5-minute-bars)
15. [Futures and options research, SPAN margins, the Kotak cross-check](#15-futures-and-options-research)
16. [News intelligence](#16-news-intelligence)
17. [The paper-trading machinery](#17-the-paper-trading-machinery)
18. [Kotak Neo integration](#18-kotak-neo-integration)
19. [Operations: supervisor, schedules, alerts, dashboard](#19-operations)
20. [Live paper sessions: what happened each day](#20-live-paper-sessions)
21. [The senior audit and the fix plan (B1 to B22)](#21-the-senior-audit-and-the-fix-plan)
22. [Tests and evidence](#22-tests-and-evidence)
23. [What is completely done](#23-what-is-completely-done)
24. [What is left, and how each item can be finished](#24-what-is-left)
25. [Real money: what is cleared, what is not, what stops it](#25-real-money)
26. [The pause of 24 Nov 2026, and how to restart](#26-the-pause-and-how-to-restart)
27. [Where everything is (file map)](#27-where-everything-is)

---

## 1. What the project is

Two things live in one repository, `gargdev07/india-day-trader-skill` (GitHub, MIT licence):

1. **The India Day Trader skill pack.** 14 Claude skills (`trader-*` folders) for a person who day trades NSE stocks
   by hand: scan charts, read news and filings, time an entry, plan the stop and target, replay the trade 10,000 times,
   size it, check it against risk limits, and build the Zerodha Kite order, which is sent only after the person types yes.
   It is a port of Jake Schincariol's US `day-trader-skill` to Indian markets.
2. **INDIA QUANT** (`india_quant/` package). A quantitative research and paper-trading system built on top of the
   pack. It answers one question honestly: *is there a rule that makes money on NSE after real costs, and can we prove
   it was not luck?* It then runs any rule that earns it on live data, with simulated money, before any real money.

**Scale:** 136 commits; about 30,000 lines of Python in `india_quant/` across 15 sub-packages; 68 test files with
1,230 test functions; 354 hash-chained experiment records; about 70 documents.

**The guiding rules, applied from the first day to the last:**

- No real-money order without the owner's explicit written decision. Live trading is locked in code.
- Rules are written down and committed **before** any result is seen (pre-registration). A failed test is final for
  that version; a strategy returns only as a new version with new rules.
- No gate is ever loosened to let a strategy through.
- No historical record is deleted. Every experiment is appended to a hash-chained log.
- The owner signs in to Kotak themself. Credentials never pass through Claude.
- No code change during a market session (09:00–15:40 IST); changes are deployed between sessions.

---

## 2. Words and units used everywhere

| term | meaning, with the calculation |
| --- | --- |
| **R** | Profit or loss of a trade measured in units of what it risked. For a stop-based trade, 1 R = (entry − stop) × shares. Example: buy at ₹500, stop ₹490, 12 shares → 1 R = ₹10 × 12 = ₹120. Selling at ₹520 gives +₹240 = **+2 R**. For options, 1 R = the structure's largest possible loss. For momentum v2 (no stop), 1 R = 10 % of the entry value, so a +10 % trade is +1.0 R. |
| **net R** | R after every cost and slippage. **gross R** is before costs. |
| **average net R (expectancy)** | Sum of net R ÷ number of trades. +0.10 R means the average trade made 10 % of what it risked, after costs. |
| **profit factor (PF)** | Sum of winning trades ÷ absolute sum of losing trades. PF 1.10 means ₹1.10 won per ₹1 lost. |
| **bootstrap lower 5 %** | Resample the trades' exit months 5,000 times with replacement (seed 20261102), recompute the average each time, take the 5th percentile. If it is above 0, there is at most about a 5 % chance the true average is zero or less. |
| **walk-forward** | For each year 2021–2025: pick the best grid variant on all years before it, use it on that year. Join those out-of-sample years and take the average. |
| **PBO (probability of backtest overfitting)** | Combinatorially symmetric cross-validation (CSCV): split the period into 10 time blocks; for each of the 252 ways to choose 5 blocks as "in sample", pick the best variant in sample and see where it ranks out of sample. PBO = share of splits where it ranks below the median. 0.5 = choosing the best variant is no better than chance. |
| **deflated Sharpe ratio (DSR)** | Bailey & López de Prado (2014): the probability that a Sharpe ratio is real after accounting for how many trials (N) were run. |
| **CAGR** | Compound annual growth rate of an account: (final ÷ start)^(1 / years) − 1. |
| **max drawdown** | Largest fall of the account from a previous peak, in % of that peak. |
| **Sharpe** | Mean of daily (or monthly) returns ÷ their standard deviation, annualised (×√252 for daily, ×√12 for monthly). No risk-free rate is subtracted. |
| **Calmar** | CAGR ÷ max drawdown. |
| **holdout** | 1 Nov 2025 – 30 Oct 2026. Data no development run is allowed to read. Each strategy version may read it once. |
| **development period** | 1 Jul 2020 – 31 Oct 2025 (signals). |
| **forward period** | From 2 Nov 2026: the only data truly unseen by any rule. |
| **liquid200 / liquid100** | Point-in-time universe: on the first session of each month, the 200 (or 100) EQ stocks with the highest median traded value (unadjusted close × volume) over the previous 63 sessions; each needs 63 sessions of history, a trade in the last 5 sessions and a close ≥ ₹50. |
| **EQ / BE / BZ series** | NSE stock series. EQ trades normally; BE/BZ are trade-for-trade (no intraday). Entries happen only on EQ days; BE/BZ days count as exit-only bars. |
| **bhavcopy** | NSE's official end-of-day file of every traded instrument. |
| **paper trading** | Real live prices, simulated orders and fills. No money moves. |
| **shadow book** | A paper book that runs research strategies which are not approved, as evidence only. |
| **main book** | The paper book that trades only approved strategies (none so far). |

---

## 3. Timeline, day by day

| date | what happened (commit evidence in brackets) |
| --- | --- |
| **1 Nov** | Skill pack ported from US to NSE (14 skills). First backtests: the opening-range breakout loses after costs. Three swing strategies pre-registered and tested once: none passes the go-live test (`research/RESULTS.md`). Phase 0 audit; live-trading lock; NSE calendar; dated cost engine. |
| **2 Nov** | NSE end-of-day data layer: 5 years ingested and validated. Strategy interface, engine, registry; ports proven exact. Validation protocol (Phase 3) frozen before any run. |
| **3 Nov** | Legacy 2020 bhavcopy dates fixed; 1:2 and 1:3 bonus detection. **Phase 3 results: no cash strategy passes validation; holdout unused.** Futures pre-registered (protocol v3). |
| **5 Nov** | Futures protocol v4. **Phase 4: no index-futures strategy passes.** Options protocol v5. **Phase 5: no index-options strategy passes.** Paper broker, portfolio risk engine, kill switch on an immutable ledger. Data revision: 10 missing weekend sessions added, every strategy re-run, no verdict changed. 30 metrics per strategy. Nine more strategies pre-registered (v7) and all rejected. Repository audit. Tester validations 1 and 2 (planted edges, look-ahead cheats): every cheat caught; real engine defects found. |
| **6–9 Nov** | Engine versions 2 and 3 pre-registered and run; engine 2 recorded as a failure; engine 3 changed trades explained one by one. |
| **10 Nov** | Validation 4 (survivorship), 5 (costs), 6 (fills and fragile parameters). Research batch 2 (four published factors): all rejected. Live module (forward tracker, paper bridge, daily run), dashboard, research-assistant skill. |
| **11 Nov** | EQ-series gap fix (protocol v15, engine 4); options leg accounting (v16); execution-liquidity policy (v17, engine 5); PBO stability study; PBO as a distribution (v18). Daily-run readiness audit: not ready. |
| **12 Nov** | Daily run repaired (F1–F9): futures refresh, NSE forward calendar, completeness watermark, exit codes, run log, lock, atomic writes, download validation. Verdict: ready to schedule. |
| **13 Nov** | Daily run 51 min → under 5 min with identical output. Yahoo split source hardened. |
| **14 Nov** | Autonomous paper engine (phases 1–3) with red-team fixes; NSE index source (v19). |
| **16 Nov** | Kotak Neo live feed and intraday paper runtime. News intelligence. Research batch 3: all 38 strategies re-tested and reproduced. opt_bull_put_spread v2 holdout: profitable but 8 trades vs 15 required → rejected. high52_trend v2, momentum_12_1 v2/v3 → rejected. Intraday shadow book. Kotak 5-minute history downloaded. First intraday backtests on 2 years of Kotak bars: six negative, gap_and_go positive. gap_and_go confirmatory test pre-registered. **First live paper session** (started 10:06). |
| **17 Nov** | Second live session: **not successful** (books crashed on a Windows file error, supervisor died, a sector defect refused all trades). Senior audit written; the fix plan written. |
| **18 Nov** | Fix plan B1 (portfolio simulator, rupee re-score), B2 (one limits file; 10 × 10 %; two sleeves), Phase 2 (one intraday simulator, no default exits, Kotak costs, SEBI protection band), B8 gate calibration (1,200 runs) → protocol v22 adopted by the owner. B12 (losing intraday strategies retired), B10/B11 data checks, B13 (Kotak nightly + quality). Momentum v2 pre-registered and frozen. |
| **19 Nov** | gap_and_go amendment 1; B14 option-chain recorder; B17 recorder/books decoupled; B20 parity report; B21 F&O policy; momentum v2 implemented (v23); B19 alerts; momentum v2 development: all four PASS. |
| **20 Nov** | Momentum v2 validation: all four PASS; holdout: plain, high52, lowvol PASS, residual FAIL. Forward test and account replay. **Unattended Kotak login** (the owner's "option C") and scheduled tasks. **gap_and_go confirmatory test: FAIL, final.** **First unattended live session.** Session fixes; option chains in the supervisor; B15 (exchange margins from NSE SPAN). Handover runbook. |
| **21–22 Nov** | Weekend. Nightly and SPAN tasks ran. |
| **23 Nov** | Monday session **missed**: the laptop did not wake. |
| **24 Nov** | Nightly fixed to cover the newest published session; SPAN download retried. B16 cross-check with Kotak's Strategy Bot started (2 of 5 trades complete). **The owner paused everything** (all tasks disabled, all processes stopped). B16 partial results pushed to branch `b16-kotak-crosscheck`. |

---

## 4. Part one: the 14 Claude skills

Plain Python 3.8+, standard library only, free public data, no API keys. Everything lands in a `trader/` folder; each
skill reads what the previous one wrote.

| skill | what it does, and how |
| --- | --- |
| `/trader-scanner` | Builds the universe from NSE's `EQUITY_L.csv` (EQ only, about 2,350 stocks). Daily setups: 20-day closing-high breakout, bull flag, reclaim of the 20-day average, oversold (RSI < 30), oversold bounce. Intraday: 15-minute opening-range breakout on Yahoo 5-minute bars. Writes `trader/watchlist.json`. |
| `/trader-news` | Google News (India) headlines and NSE corporate announcements per stock, new items only, tagged (earnings, deal, SEBI/RBI …), in IST. `--gate` mode: trusted sources only → CLEAR / CAUTION / BLOCK. |
| `/trader-entry` | Opening range = first 15 minutes after 09:15. Entry = first completed bar that **closes** above the range high (or a level given). Says waiting / triggered / expired. Long only. |
| `/trader-exit` | Stop at the range midpoint by default (or the range low, a price, a %, an ATR multiple), rounded **down** onto NSE's tick grid; target 2 R; flat by 15:15. Refuses a stop ≥ entry, a target ≤ entry, or a stop inside the spread. |
| `/trader-timemachine` | Rebuilds the rest of the day 10,000 times from the stock's own last ~60 days of 5-minute bars, plus every past session where the setup fired. Prints odds of target first / stop first / neither. |
| `/trader-budget` | Whole shares that fit four limits: max loss a trade, position cap, max order, cash after buffer. Says which limit decided. |
| `/trader-risk` | PASS / BLOCK: stop required, loss at stop ≤ max loss, reward:risk minimum, daily loss limit, trades a day, entry window, NSE open, blocked symbols, duplicates. Exits are never blocked. |
| `/trader-broker` | Shows the ticket and the exact Zerodha Kite `place_order` call. Dry run by default; with `paper: false` it still needs the person's typed yes and Claude's own Allow-once card. Kite has no intraday bracket: entry, then an SL-M stop once filled; the target is an alert. |
| `/trader-alerts` | Stop, target, "flat by 15:15", price levels, % moves, the opening bell; each rings once. Knows NSE 2026 holidays. |
| `/trader-analyst` | Quarterly results from Screener.in: sales, operating profit and margin, net profit, EPS, QoQ and YoY, ₹ crore. |
| `/trader-flows` | Bulk and block deals, FPI flows (NSDL), FII/DII participant open interest, SEBI Reg 29 and insider filings. |
| `/trader-backtest` | Replays the exact breakout rule on ~60 sessions with slippage, whole shares, daily limits and Zerodha's intraday charges. |
| `/trader-goal` | Turns a money goal into rules and computes the odds by 10,000 simulated accounts. |
| `/trader-research` | Read-only summaries of INDIA QUANT's records. |

### Worked example from the README (real data, BAJAJ-AUTO, 30 Oct 2026)

- Opening range ₹10,314–₹10,386. The 09:40 bar closed at ₹10,402, which is 0.15 % above the top. That was the entry.
- Stop at the range midpoint: (10,314 + 10,386) ÷ 2 = **₹10,350**. The tick is ₹1 above ₹10,000. Risk = 10,402 − 10,350 = **₹52 a share**.
- Target 2 R: 10,402 + 2 × 52 = **₹10,506**.
- Time Machine (10,000 replays, 59 sessions, seed 19): target first 27.5 %, stop first 63.0 %, neither 9.5 %.
- Real history: of 32 times the rule fired, it hit the target 7 times, the stop 15 times, and neither 10 times.
- Budget with ₹1,00,000 and a ₹1,000 max loss: 1,000 ÷ 52 = 19 shares by risk. The 75 % position cap (₹75,000 ÷ 10,402) allows only **7 shares** = ₹72,814. Loss at the stop: 7 × 52 = **₹364**.
- Risk check: PASS. 8 shares would be blocked, being over the ₹80,000 max order.

### What the pack's own backtests found (1 Nov)

- **The breakout rule:** Nifty 50, 60 sessions (5 Aug – 30 Oct 2026). 180 trades, 33.9 % winners.
  - Average −0.17 R before costs and **−0.36 R after**: −₹18,973 on ₹1,00,000, of which ₹13,162 was charges.
  - Every variant tried lost after costs.
- **The ₹3,000 goal:** ₹3,000, target +₹2,000, max loss ₹800. A trade can risk only about ₹16, and charges take about 0.2 R a trade.
  - Of 10,000 simulated accounts, 0.0 % reached the target within a year and 64.8 % hit the max loss.
  - With 5× leverage: 0.3 % and 91.0 %.
- **Daily setups** (about 18,000 Nifty 50 trades, Nov 2021 – Oct 2026): none made money after costs. Only `oversold` beat a buy-anything baseline (+0.05 to +0.11 R), and its range still includes zero.

---

## 5. Part two: the INDIA QUANT system, architecture

```
                 NSE archives (bhavcopy, F&O, SPAN, index)        Kotak Neo (live feed, 5-min history, chain)
                          │                                                   │
              india_quant.data (ingest, validate, adjust)          india_quant.broker.kotak (login vault, recorder)
                          │                                                   │
                     ../qdata (parquet)                        ../market_feed journals, ../market_history
                          │                                                   │
   ┌──────────── research ┴──────────────┐                       ┌── intraday ┴── (candles, strategies)
   │ strategy library + registry          │                       │  main book (approved only)  ┐
   │ simulators (cash, futures, options)  │                       │  shadow book (research)     ├─ paper broker
   │ runner: protocol gates, audits       │                       │  daily engine + shadow      ┘  + risk engine
   │ experiments.jsonl (hash chain)       │                       │        + ledger.sqlite (hash-chained)
   └──────────────────────────────────────┘                       └───────────────┬──────────────
                          │                                                     │
                     LEADERBOARD, reports                   ops: supervisor, alerts, parity, verify, dashboard
```

| package | job |
| --- | --- |
| `india_quant/safety.py` | `LIVE_TRADING_ENABLED = False`. Every path that could lead to an order checks it. |
| `calendar.py`, `config/calendar/nse.json` | NSE sessions, holidays, special (weekend) sessions. |
| `costs.py`, `config/costs/*.json` | Dated cost engine (section 7). Refuses a date with no schedule rather than guess. |
| `limits.py`, `config/limits/portfolio.json` | The one source of sizing and portfolio limits (section 9). |
| `liquidity.py` | Execution-liquidity policy, shared by backtest and paper. |
| `protection.py` | SEBI retail-algo market-order protection band. |
| `data/` | NSE downloads, validation, split/bonus adjustment, column cache, index closes, atomic writes. |
| `strategy/` | Strategy interface, library (cash, futures, options, momentum v2), registry with locked fingerprints, simulators. |
| `research/` | Runner and gates, statistics (bootstrap, PBO, DSR), look-ahead audit, survivorship check, cost reconciliation, fill audit, options check, portfolio simulator, momentum forward test, SPAN margins, synthetic markets. |
| `futures/`, `options/` | Futures series and roll; options chain, Greeks, multi-leg simulator. |
| `paper/` | Paper broker, matching, append-only hash-chained SQLite ledger, kill switch. |
| `risk/` | Portfolio risk engine (limits on every order). |
| `engine/` | Event-driven daily paper engine: signals → risk → orders → fills → ledger; shadow evaluation; recovery. |
| `intraday/` | Tick validation, candle engine, intraday strategies, runtime, shadow book, session report, research simulator. |
| `live/` | Forward tracker, paper bridge, nightly daily run. |
| `news/` | Feeds, classification, entity resolution, news risk gate. |
| `broker/` | Feed and journal abstractions; `kotak/` (session, login vault, recorder, history, chain, nightly, quality). |
| `ops/` | Supervisor, alerts, parity, verify, report, freeze, dashboard API. |

---

## 6. Data: where every number comes from

| need | source | grade | coverage |
| --- | --- | --- | --- |
| Cash end-of-day prices, all series | NSE CM bhavcopy | official | 2016 → newest session (warm-up from 2016; research from Jul 2020) |
| Splits and bonuses | derived from bhavcopy price breaks + ISIN follow-ons, cross-checked with Yahoo | derived | 735 confirmed. An unconfirmed jump is flagged and the trade dropped, never guessed. The split check flags moves beyond 4× either way (it was 5×; it missed MOMOMENTUM's exact 1:5). |
| Instrument master | built from the same bhavcopies | official | Every security that ever traded, so delisted stocks stay in (survivorship). |
| Index futures and options | NSE F&O bhavcopy | official | NIFTY, BANKNIFTY |
| Nifty 50 / Bank Nifty closes | Yahoo (development, holdout); NSE F&O underlying price (forward, protocol v19) | unofficial / official | They agree to the paisa on 581 / 580 shared sessions. |
| Industry labels | NSE Nifty 500 list | official, current only | Not point in time: a known look-ahead in sector_momentum. |
| Intraday bars | Kotak Neo historical API, 5-minute | broker | 261 symbols; 219 from 22 Nov 2021 (about 90,000 bars each). |
| Live ticks | Kotak Neo WebSocket (SFeed) | broker | Recorded every session. About 1 snapshot a second per instrument. |
| Option chain intraday | Kotak option-chain API, every 5 minutes | broker | From 20 Nov 2026 (forward only). |
| Margins | NSE Clearing daily SPAN file | official | From 19 Nov 2026. |
| News | NSE announcements and board meetings, RBI, SEBI feeds (live); GDELT 1.0 (2020–2024 history) | official / public | Live archive from 16 Nov 2026. |
| Bid/ask history | none free | – | Spreads are modelled, never assumed zero. |

**Quality checks built in:** a download is validated before use; a day's completeness watermark; weekend special
sessions included (10 had been missed, then added); BE/BZ days as exit-only bars; Kotak bars against the bhavcopy (section 18).

**Kotak vs NSE (first full check, 18 Nov):** 290,325 stock-days checked.
- Passed: 271,856.
- **Quarantined: 14,342 (4.9 %).** Failures: range 12,613, candles 1,385, volume 604.
- Truncated: 11,866, reported only.

Findings:
- Kotak adjusts past **prices** for splits, but not past **volumes**.
- Kotak also adjusts for demergers and rights issues, which NSE's series does not. RELIANCE before the July 2023 Jio Financial demerger is about 9 % apart.
- Since Aug 2026, Kotak serves each day only up to the 15:10 candle.
- The volume rule: Kotak may be up to 2 % above NSE and up to 10 % below it, because NSE's volume includes block windows and the closing session.

---

## 7. Costs: how every rupee of charges is calculated

Every order is costed by date from `config/costs/`. Rates are % of order value (for options, of premium).

**Statutory charges (all brokers, `nse_statutory.json`):**

| charge | cash intraday | cash delivery | futures | options |
| --- | --- | --- | --- | --- |
| STT | 0.025 % sell | 0.1 % both sides | 0.01 % → 0.0125 % (Apr 2023) → 0.02 % (Oct 2024) → **0.05 % (Apr 2026)**, sell | 0.05 % → 0.0625 % → 0.1 % → **0.15 % (Apr 2026)**, sell |
| NSE exchange + IPFT (from Oct 2024) | 0.00307 % | 0.00307 % | 0.00183 % | 0.03553 % |
| SEBI fee | 0.0001 % (₹10 per crore) | same | same | same |
| stamp duty (buy) | 0.003 % | 0.015 % | 0.002 % | 0.003 % |
| GST | 18 % on (brokerage + exchange + SEBI) | same | same | same |

**Brokerage:**
- **Zerodha** (the research default): intraday and futures 0.03 % capped at ₹20 an order; options ₹20 flat; delivery ₹0. DP charge ₹15.34 per sell.
- **Kotak Neo, API channel:** ₹0 on everything.
- **Kotak Neo, app channel:** intraday ₹10 or 0.05 % (lower); delivery 0.20 %; F&O ₹10. DP charge 0.04 % of the value sold, minimum ₹20.
- Research stays on Zerodha until a real Kotak contract note reconciles to the rupee. ₹0 brokerage on an unverified tariff would make every result look better.

**Worked example 1: ₹1,00,000 delivery round trip, Zerodha, flat price**
- Buy: brokerage 0 + STT 100 + exchange 3.07 + SEBI 0.10 + stamp 15.00 + GST 0.18 × (3.07 + 0.10) = 0.57 → **₹118.74**
- Sell: STT 100 + exchange 3.07 + SEBI 0.10 + GST 0.57 + DP 15.34 → **₹119.08**
- Round trip ≈ **₹237.82 = 0.24 %**. A monthly momentum trade that gains 10 % keeps about 9.76 %.

**Worked example 2: ₹1,00,000 intraday round trip**
- Zerodha: brokerage min(₹30, ₹20) × 2 = 40; STT 25; exchange 6.14; SEBI 0.20; stamp 3.00; GST 0.18 × 46.34 = 8.34 → **₹82.68 (0.083 %)**.
- Kotak API: brokerage 0, GST 0.18 × 6.34 = 1.14 → **₹35.48 (0.035 %)**.
- With a ₹500 stock, a ₹5 stop and ₹1,00,000 traded (200 shares, 1 R = ₹1,000), Zerodha's costs are 0.083 R a trade before slippage. This is why short-term rules die on costs.

**Slippage and spread (assumptions, not measurements).** Per fill: cash 3 bps, futures 2 bps, options 100 bps.
- Modelled half-spread for cash depends on the 20-session median traded value:
  - ≥ ₹100 crore: 5 bps;
  - ≥ ₹20 crore: 8 bps;
  - ≥ ₹5 crore: 15 bps;
  - otherwise: 30 bps.

**Verified:** the cost engine equals an independent reference on 5,248 orders and 4 hand examples. 14 of 14 planted cost faults were caught. 21 of 21 real cash and futures strategies reconcile.

---

## 8. Execution model: how a simulated fill is priced

**Backtest (daily):**
- Entry at the next session's open, plus slippage.
- A gap through the stop fills at the open.
- If stop and target are touched in the same bar, the stop counts.
- Prices are rounded to NSE's tick grid.
- Stock exits are carried, never blocked.

**Liquidity policy (protocol v17):**
- Stock entries are capped by trailing volume and value.
- Thin option legs fill late, with their hedges kept.
- The gate flags cash orders over 1 % of day volume. 5 of about 63,600 trades did this, all in volatility_expansion.

**Backtest (intraday, one simulator since B3):**
- Entry at the next 5-minute bar's open.
- Every exit pays slippage, including the target.
- Square-off at the open of the **15:10** bar.
- The previous close is NSE's official `close_raw`.

**SEBI retail-algo protection band (B6).** A MARKET order through a broker API becomes a LIMIT at the last price ± a band:

| instrument | band |
| --- | --- |
| cash and futures | 2 % to ₹100; 1 % to ₹500; 0.5 % above |
| options | ₹0.10 to ₹1; 10 % to ₹5; 5 % to ₹10; 3 % to ₹100; 2 % to ₹500; 1 % above |

- Beyond the band the order rests or expires: an intraday open beyond the band is a **missed trade**.
- The owner decided (18 Nov) that daily entries are sent after the open, at the opening price. Measured from the previous close instead, 20–33 % of daily entries would have been missed.

**Paper broker (live):**
- 500 ms latency.
- Fills at the far side of the book plus slippage.
- At most 10 % of the volume traded since the previous quote; nothing fills when volume is unknown.
- Square-off at 15:12.

---

## 9. Sizing and risk limits

**Research sizing (protocol):** ₹1,000 maximum loss a trade; a position capped at 75 % of ₹1,00,000.
- Shares = min(floor(1,000 ÷ stop distance), floor(75,000 ÷ entry)).
- Momentum v2 has no stop. It is sized by weight; 1 R = 10 % of entry value.

**Live/paper limits (`config/limits/portfolio.json`, decided by the owner on 18 Nov, fix plan B2):**

| | trading sleeve | portfolio sleeve |
| --- | --- | --- |
| share of capital | 30 % | 70 % |
| strategy kinds | per-stock, intraday, futures, options | cross-sectional monthly portfolios |
| sizing | 0.5 % of the sleeve at the stop, capped by position size | equal weight, 10 % of the sleeve |
| positions | 5, each ≤ 20 % | 10, each ≤ 10 % |
| other caps | 1 % a trade, 3 % open risk, 2 % risk a strategy, 40 % exposure a strategy, 80 % gross | 100 % gross |
| own drawdown | pause new entries at 10 % | pause new entries at 20 % (never forced to sell) |

Account-wide limits:
- Largest order ₹50,000.
- Cash buffer 10 %.
- Daily loss 2 %, weekly loss 4 %.
- 6 losses in a row.
- Sector exposure 30 %.
- Participation 5 % of volume.
- Quote age 10 s; feed silence 60 s.
- No naked short options.
- **Account kill switch 17 %.**

**Why 17 %:** the kill must not fire before a sleeve's own pause. The weighted sum is 0.3 × 10 + 0.7 × 20 = **17**. It was 10 % with one pool.

**Worked sizing example (trading sleeve, ₹1,00,000 account):**
- The sleeve is ₹30,000, so the risk budget is 0.5 % × 30,000 = **₹150**.
- Buy at ₹500 with the stop at ₹490 (₹10 a share): by risk, 15 shares.
- The position cap is 20 % × 30,000 = ₹6,000, which allows 12 shares. The order cap of ₹50,000 allows 100.
- **12 shares** (₹6,000). Risk at the stop is ₹120 = 0.4 % of the sleeve.

Limits refuse new risk; they **never block getting out**.

---

## 10. The validation protocol: how a strategy is judged

`config/research/protocol.json`, its sha256 locked in `research/protocol_lock.json`. The engine refuses to run under
a different protocol. Current version **v23**. Every change has a new version, a date and a written reason, made before
the runs it affects.

**Stage 1, development** (base rules, base costs). Pass → BACKTESTED; fail → REJECTED.
- ≥ 200 trades (100 for monthly cross-sectional strategies);
- average net R > 0;
- profit factor ≥ 1.10.

**Stage 2, validation.** Every check must hold. Pass → VALIDATION; fail → REJECTED.

| check | rule |
| --- | --- |
| bootstrap | 5th percentile of the mean net R > 0 |
| stressed costs | average net R > 0 with costs × 2 |
| stressed slippage | > 0 at 10 bps a fill |
| walk-forward | joined out-of-sample average > 0, ≥ 3 positive folds |
| stability | base rules positive in ≥ 3 of 5 years |
| sensitivity | ≥ 70 % of the 3 × 3 pre-registered grid positive |
| overfitting | PBO ≤ 0.30. **From v22, reported only** for versions registered after 18 Nov 2026 |
| breadth | positive in both universe halves (ranks 1–100, 101–200) |
| concentration | positive without the 5 best stocks |

**Stage 3, holdout.** Run once, from a committed clean tree; its opening is recorded before the result. Pass → PAPER_APPROVED (paper only); fail → REJECTED.
- ≥ 30 trades (20 for cross-sectional);
- average net R > 0;
- > 0 with costs × 1.5.

**Audits inside the development gate:** look-ahead (causality), survivorship, cost reconciliation, fill audit, options leg check.

**Records:** every run appends a hash-chained line to `research/experiments.jsonl`. Each line holds:
- the git commit;
- the strategy fingerprint;
- the protocol hash;
- the data hash;
- the checks and metrics;
- the trades file's hash.

There are 354 records (E00001–E00354). `python -m india_quant.research verify` checks the chain.

**Protocol history:**

| version | change |
| --- | --- |
| v1–v2 | cash |
| v3–v4 | futures |
| v5 | options |
| v6 | weekend data revision |
| v7 | nine more strategies |
| v8 | look-ahead audit |
| v9–v10 | engine repairs |
| v11 | survivorship |
| v12 | costs |
| v13 | fills and fragility |
| v14 | batch 2 |
| v15 | EQ-series gaps |
| v16 | options legs |
| v17 | liquidity |
| v18 | PBO distribution |
| v19 | NSE index closes |
| v20 | ETFs out of the stock universe |
| v21 | momentum_12_1 grid |
| **v22** | PBO reported, not a gate, for new versions |
| **v23** | momentum v2 grids |

**Trials so far (`research/TRIALS.md`):** 313 trials (188 in the chain, 125 outside it), 48 strategy versions looked at, 39 families. This N is what the deflated Sharpe uses.

---

## 11. Testing the tester

Before trusting a "rejected", the gate itself was tested on synthetic markets with a known truth. Each study's criteria
were pre-registered (`research/tester_validation/`).

| study | result |
| --- | --- |
| 1. Planted edge / noise / loser | A planted edge passed 26 of 30 (24 needed). Noise: 0 of 120. Loser: 0 of 30. 10 of 10 repeats identical. **Finding:** edges near +0.05 R pass only 3–9 of 30, so a rejection means "not confirmed", not "no edge". |
| 2. Look-ahead | 35 of 35 planted cheats caught, 26 of which had passed every performance check. 0 of 10 false alarms. **Found a real engine look-ahead:** monthly picks were dropped when the stock had no bar on the next rebalance (2–4 % of trades); also 5 scanner rules read split-adjusted price levels. |
| 3. Engine repair | Engine 2 failed (options lost half their trades) and is kept as a record. Engine 3: 1 of about 66,000 changed trades unexplained. No verdict moved. |
| 4. Survivorship | 5 of 5 survivors-only datasets caught; 0 of 10 false flags. Real data: 13 of 13 clean, 0 of 2,662 missing. The survivors-only trap had passed every performance check on 2 seeds (+0.20 R vs −0.13 R with the failures). |
| 5. Costs | Engine = reference on 5,248 orders. 14 of 14 faults caught. 21 of 21 real strategies reconcile. |
| 6. Fills and fragility | 11 of 11 fill faults caught. A knife-edge strategy rejected 10 of 10. F6 failed: 5 of about 63,600 real trades exceeded 1 % of day volume. |
| EQ-series gaps | 82 trades held through BE/BZ gaps had added +92.6 R. After the fix they add +25.1 R. 17 strategies revised; no verdict changed. |
| Options legs | 2,291 options trades re-run leg by leg: identical, 0 problems. A latent bug was fixed: legs larger than one lot had been costed as one lot. |
| 8. PBO stability | PBO from one block setup varies widely: a no-edge control gave 0.09–0.58. |
| 9. PBO as a distribution | Adopted for new strategies (v18). |
| **B8. Gate calibration** | 1,200 synthetic runs through the real v21 code (table below). |

**Gate calibration (B8, 18 Nov):**

| planted Sharpe (measured) | v21 pass rate | v21 without PBO (S1) | with deflated Sharpe |
| --- | --- | --- | --- |
| 0, noise (−1.18) | 0 % | 0 % | 0 % |
| 0.5 (0.71) | 19.5 % | 27 % | 0 % |
| 0.8 (1.02) | 34.5 % | 49 % | 0 % |
| 1.0 (1.23) | 47.5 % | 67 % | 0 % |
| 1.5 (1.76) | 69 % | 95.5 % | 0–1.5 % |

The pre-registered rule asked for ≤ 5 % false passes and ≥ 60 % passes at Sharpe 1.0, and it chose S1. **The owner adopted v22.**
- Caveat recorded beforehand: at a measured Sharpe of about 1.0, S1 still passes only 49 %.
- The deflated Sharpe rejected every planted edge at our trial count, so it is reported, never a gate.

---

## 12. Every strategy and its verdict

Development figures are net of costs, in R. Status file: `research/strategy_status.json`.

### Cash equities, stop-based

| strategy | trades | avg net R | PF | verdict and reason |
| --- | --- | --- | --- | --- |
| breakout_20d | 14,128 | −0.052 | 0.88 | REJECTED: loses after costs |
| bull_flag | 5,239 | −0.052 | 0.87 | REJECTED: loses |
| reclaim_ma20 | 12,160 | −0.017 | 0.96 | REJECTED: loses |
| rvol_breakout | 3,488 | −0.030 | 0.95 | REJECTED: loses |
| volatility_expansion | 10,586 | −0.041 | 0.92 | REJECTED: loses |
| rsi2_trend | 7,684 | +0.008 | 1.04 | REJECTED: PF < 1.10 |
| oversold v2 | 2,714 | +0.065 | 1.18 | REJECTED: bootstrap and PBO |
| oversold_bounce v2 | 2,422 | +0.045 | 1.14 | REJECTED: bootstrap, costs × 2, PBO |
| trend_pullback | 314 | +0.144 | 1.47 | REJECTED: PBO 0.69 |
| high52_trend v2 | – | +0.127 | 1.36 | REJECTED: positive in only 2 of 5 years |

### Cross-sectional (monthly portfolios)

| strategy | avg net R | verdict and reason |
| --- | --- | --- |
| momentum_12_1 v3 | +0.181 (PF 1.50) | REJECTED: PBO 0.92 |
| lowvol_momentum | +0.162 to +0.19 | REJECTED: PBO 0.47; every other check passed |
| frog_in_pan | +0.119 | REJECTED: PBO |
| residual_momentum | +0.122 | REJECTED: PBO, bootstrap |
| rs_momentum | +0.084 to +0.108 | REJECTED: 2 of 5 positive years |
| sector_momentum | +0.087 to +0.100 | REJECTED: bootstrap, PBO, one half, best-5 |
| low_volatility | +0.062 | REJECTED: bootstrap |
| **mom2_plain, mom2_high52, mom2_lowvol** | see section 13 | **SUSPENDED**: passed all three stages, waiting on the forward test and the owner's decision |
| mom2_residual | +0.13 dev / −0.08 holdout | REJECTED (final): holdout |

### Index futures (NIFTY, BANKNIFTY monthly)

| strategy | trades | avg net R | verdict and reason |
| --- | --- | --- | --- |
| fut_turn_of_month | 114 | +0.157 | REJECTED: bootstrap −0.014, PBO 0.58; effect fading (−0.09 in 2024, −0.18 in 2025) |
| fut_basis_reversion | 177 | +0.081 | REJECTED: PBO 0.73, bootstrap |
| fut_vol_breakout | 259 | +0.082 | REJECTED: bootstrap, only 44 % of the grid positive |
| fut_weekly_momentum | 554 | +0.007 | REJECTED: PF 1.03 |
| fut_rsi2 | 135 | −0.049 | REJECTED: loses |
| fut_donchian | 67 | −0.224 | REJECTED: loses, too few trades |
| fut_tsmom | 126 | −0.350 | REJECTED: loses; 69 of 126 hit the 3 × ATR stop (the paper's version has no stop and was not tested) |
| fut_basis_carry | 128 | −0.178 | REJECTED: loses |

### Index options (NIFTY, BANKNIFTY, end of day)

| strategy | trades | win % | avg net R | verdict and reason |
| --- | --- | --- | --- | --- |
| opt_bull_put_spread v1 | 103 | 90 % | +0.051 | REJECTED: PBO 0.41 (0.238 after the liquidity revision, but its status stays REJECTED) |
| opt_bull_put_spread v2 | holdout 8 | 7 of 8 | +0.052 | REJECTED: 8 holdout trades vs the 15 minimum |
| opt_monthly_condor | 128 | 72 % | −0.051 | REJECTED: loses |
| opt_weekly_condor | 518 | 54 % | −0.081 | REJECTED: loses |
| opt_straddle_low_iv | 55 | 42 % | −0.032 | REJECTED: loses, too few trades |
| opt_expiry_day_condor | 476 | 67 % | −0.036 | REJECTED: loses. **Caveat:** +0.084 R before charges; at half the costs it would pass narrowly |
| opt_expiry_straddle | 492 | 33 % | −0.138 | REJECTED |
| opt_breakout_long_weekly | 263 | 32 % | −0.188 | REJECTED |
| opt_tsmom_long_option | 128 | 27 % | −0.261 | REJECTED |
| opt_tsmom_debit_spread | 128 | 29 % | −0.265 | REJECTED |

### Intraday (Kotak 5-minute bars, section 14)

| strategy | verdict |
| --- | --- |
| orb_15m, vwap_reclaim, intraday_orb_volume, intraday_vwap_reclaim, intraday_mean_reversion | REJECTED / retired: negative after costs, 90 % range below zero |
| intraday_orb | kept only as the **plumbing probe**, not a strategy (avg −0.097 R) |
| gap_and_go | REJECTED (final): its confirmatory test failed |

### Not testable

**Post-results drift (B11):** there is no point-in-time archive of filing times for 2020–2025. It would need a licensed archive.

**Why so many fail.**
- Short-term chart rules trade too often, and Indian costs (STT, stamp, slippage) eat any small edge.
- Momentum-type rules show real raw returns, but about 500 monthly trades in five years cannot separate a real edge from a lucky parameter choice.
- What would settle it is more independent data (forward trading, a longer history, another market), not more tuning.

---

## 13. Momentum v2: the three survivors

Pre-registered and frozen on 18 Nov, before any run (E00336). Its rules:
- **Universe:** liquid200, point in time, fund units excluded.
- **Signals:**
  - plain 12-1 month return;
  - proximity to the 52-week high;
  - 12-1 return divided by volatility;
  - residual momentum.
- **Portfolio:** top N (10, 15 or 20), equal weight or inverse volatility, rebalanced on the first session of each month.
- **No stop.** A regime filter (Nifty above its 200-day average) is only a variant.
- **Execution:** the next open, the protection band and Zerodha costs.

| family | development | validation | holdout (secondary) | status |
| --- | --- | --- | --- | --- |
| mom2_plain | 326 trades, +1.29 R, PF 3.33 | walk-forward +0.81 R, 5 of 5 years, 12 of 12 variants positive | 64 trades, +1.43 R (+1.41 at costs × 1.5) | SUSPENDED |
| mom2_high52 | 708, +0.23 R, PF 1.72 | WF +0.14 R, 4 of 5 years | 128, +0.13 R | SUSPENDED |
| mom2_lowvol | 346, +1.00 R, PF 3.16 | WF +0.68 R, 5 of 5 years | 67, +1.27 R | SUSPENDED |
| mom2_residual | 855, +0.13 R | WF +0.03 R, 3 of 5 | **158, −0.08 R** | REJECTED |

**Why SUSPENDED and not approved:**
- The holdout counts as **secondary**, because momentum_12_1@1 had already looked at that year on 1 Nov. This was the owner's decision.
- PBO is high (plain 0.72, high52 0.89, lowvol 0.75), and is reported only under v22.
- The deflated Sharpe is near 0 at N = 313: after this many trials, no single backtest rules out luck.

**On one ₹1 lakh account (B1 replay, Zerodha costs):**

| family | period | CAGR | max DD | Sharpe | NIFTYBEES |
| --- | --- | --- | --- | --- | --- |
| plain | development | 41.9 % | 38.0 % | 1.46 | 19.6 % |
| plain | holdout | 60.3 % | 13.9 % | 2.26 | −9.4 % |
| high52 | development | 19.9 % | 29.2 % | 1.14 | 19.6 % |
| high52 | holdout | 9.0 % | 14.0 % | 0.63 | −9.4 % |
| lowvol | development | 38.6 % | 34.9 % | 1.55 | 19.6 % |
| lowvol | holdout | 54.0 % | 15.3 % | 2.19 | −9.4 % |

**Concentration warning:** one stock, CUPID (₹49 → ₹324 over the holdout), gave +55.8 R of plain's 64 holdout trades. Without it, plain's holdout average is about +0.57 R instead of +1.43 R.

**Forward paper test (from 2 Nov 2026), through 23 Nov.** Every position is still open, marked at its last close:

| family | holdings | avg net R so far |
| --- | --- | --- |
| mom2_plain | 14 | −0.02 R |
| mom2_high52 | 15 | +0.45 R |
| mom2_lowvol | 14 | −0.04 R |

Worked example: ATHERENERG was bought at ₹1,775.13 and last closed at ₹1,978.61.
- Gross gain = 11.46 % = 1.146 R (1 R = 10 %).
- After costs (about 0.4 % ≈ 0.04 R): **+1.1056 R**, as the table shows.

The next rebalance is **1 Dec 2026**. The forward test needs 3–6 rebalances before any decision.

---

## 14. Intraday research on Kotak 5-minute bars

**First run (16 Nov, 50 symbols, Nov 2024 – Nov 2026):** six strategies were negative and gap_and_go was positive.

**B3 revision (18 Nov):** one fixed simulator, 2021-11-22 to 2026-11-13. Slippage on every exit and the protection band applied.

| strategy | trades | avg net R | 90 % range |
| --- | --- | --- | --- |
| intraday_orb | 24,589 | −0.097 | [−0.107, −0.088] |
| intraday_orb_volume | 3,219 | −0.098 | [−0.126, −0.070] |
| intraday_vwap_reclaim | 14,611 | −0.194 | [−0.209, −0.177] |
| orb_15m | 24,408 | −0.184 | [−0.198, −0.171] |
| vwap_reclaim | 24,966 | −0.172 | [−0.182, −0.162] |
| intraday_mean_reversion | 8,754 | −0.549 | [−0.566, −0.532] |
| gap_and_go (only from 15 Nov 2024) | 229 | +0.129 | [+0.038, +0.223] |

**gap_and_go confirmatory test (B10, 20 Nov, E00354).** Pre-registered before new data was fetched; amendment 1 uses the adjusted previous close. Coverage: sample A 91.1 %, sample B 98.9 %.
- **Sample A** (22 Nov 2021 – 14 Nov 2024, unseen): 509 trades, **−0.047 R**, PF 0.875; passed only 2 of 12 gates.
- **Sample B** (after 15 Nov 2024, the 50 seen symbols left out): 315 trades, +0.047 R; bootstrap lower bound −0.070, failed.
- **FAIL, final.** It was retired from the shadow book, and there will be no gap_and_go v2.

---

## 15. Futures and options research

**F&O policy (B21):** research and forward tracking only. Before any F&O deployment:
- account capital ≥ 3 × the measured exchange margin;
- a pass under v22 including the holdout;
- agreement with the Kotak cross-check.

One NIFTY lot (65 × ~₹25,800 ≈ ₹16.8 lakh notional) is far beyond a ₹1 lakh account.

**Exchange margins from NSE SPAN (B15).** Kotak's margin API prices one order at a time, so the exchange's own SPAN
file is used instead.

Calculation:
- **SPAN** = the worst of 16 scenarios on the summed risk arrays of all legs, plus the calendar-spread charge.
- **Exposure** = 2 % of notional on each future and each short option.
- **Total** = SPAN + exposure.

Worked example, NIFTY bull put spread, 23 Nov, spot 25,349.65, lot 65:
- Exposure = 0.02 × 25,349.65 × 65 = **₹32,955**.
- SPAN = **₹7,576**.
- Total **₹40,530**.
- The paper simulator's rule gave ₹28,788, an error of (28,788 − 40,530) ÷ 40,530 = **−29.0 %**.

| structure (NIFTY, 1 lot, 23 Nov) | exchange total | simulator | simulator error |
| --- | --- | --- | --- |
| long future | ₹1,87,867 | ₹2,48,671 | +32 % |
| naked short put | ₹1,69,342 | ₹3,45,334 | +104 % |
| short straddle | ₹1,88,632 | ₹6,92,010 | +267 % |
| bull put spread | ₹40,530 | ₹28,788 | −29 % |
| iron condor | ₹70,689 | ₹47,531 | −33 % |

**Meaning:** the simulator asks far too much margin for naked shorts. For hedged spreads it asks **too little** (−29 % to −58 % across days), because it leaves out the exposure margin. Any F&O return-on-capital that leaned on it was overstated.

**B16: cross-check against Kotak's own backtester (in progress, paused).** Kotak's Strategy Bot sits at Kotak Neo → More → Trading tools → Algo Trading. It backtests NIFTY/BANKNIFTY option structures on 1-minute prices. The owner entered each trade, and Claude read the result page.

| trade | ours (per unit) | Kotak (per unit) | note |
| --- | --- | --- | --- |
| 4: expiry-day long straddle, NIFTY 26000, 28 Oct 2025 | −52.75 | −80.80 (−₹5,252 ÷ 65) | 22 % of premium apart |
| 2: weekly iron condor, exact strikes | +41.35 | +29.85 (₹1,940.25 ÷ 65) | 22.6 % of credit apart |
| 1: bull put spread, leg 25600 PE | 80.00 → 31.70 | 77.45 → 34.65 | entry within 3 %, exit 9 % off |
| 3 (monthly condor), 5 (low-IV straddle) | – | not run | paused |

**Findings so far:**
- Strikes and direction agree.
- The gap comes from timing. Ours fills at the bhavcopy day open and close; Kotak fills at 09:16 and 15:29 one-minute prices.
- The day's "open" price of far-OTM hedge legs is stale and cheap, so **our condor credit is overstated by roughly 18–22 %**.
- Kotak applies today's lot size (65) to old dates, so the comparison is per unit.
- Raw results are on branch `b16-kotak-crosscheck`, in `research/kotak_crosscheck/raw_2026-11-24.json`.

---

## 16. News intelligence

`india_quant/news`: polls NSE announcements and board meetings, RBI and SEBI feeds; stores them in a hash-chained archive (`../news_store`).
- **Classifies** each item (earnings, deal, legal, regulatory, management, macro) with a severity of 1–5.
- **Resolves entities**: "Reserve Bank of India" is never Bank of India; ambiguous names are reported; unknown names stay unresolved.
- **Gates new entries:** it refuses a severe company event, a results window, a market-wide event or a stale mandatory source. **It never gates an exit.**
- The demo passes 10 of 10 criteria; a replay gives an identical ledger (3,433 events).

**Does news help returns?** The test ran 17 cash strategies with and without the news filter, plus 119 variants.
- The expectancy changed by more than one standard error in only 1 of 17.
- The gate is a **risk control, not a signal**.

---

## 17. The paper-trading machinery

- **Paper broker:** fills, positions, cash and the kill switch, all on one append-only, hash-chained SQLite ledger. A restart replays that one file. Real ledgers use `synchronous=FULL`; throwaway replay ledgers skip the fsync (`scratch()`).
- **Two risk layers on every order:**
  - engine risk: order size, event age, test-instrument rule;
  - portfolio risk engine: every limit in section 9.
- **Daily engine (`india_quant.engine`):** event → validate → mark and fill → sync orders → strategies → signal → risk → order → ledger.
  - Every position has an exit spec. A strategy without its own exits is refused at start-up (B4).
  - Only strategies with status PAPER_APPROVED or PAPER_ACTIVE may place orders. None has either status, so the main books trade nothing.
- **Intraday runtime:**
  - ticks → validation (stale, duplicate, crossed, out of order) → 1/5/15-minute candles (a candle closes 2 s after its end; late ticks are counted, never applied);
  - strategies on completed candles → the paper broker.
- **Recorder and followers (B17):** the recorder only writes journals. The main and shadow books are journal followers. A crashed book is restarted (up to 5 times) and catches up, ending with the same fills.
- **Shadow books:** run unapproved strategies as evidence only. Isolated, never ordering.
- **Forward tracker and bridge (`india_quant.live`):** the nightly run fetches NSE data, advances the forward tracker and the paper bridge, and writes reports.

---

## 18. Kotak Neo integration

| piece | what it does |
| --- | --- |
| `session.py`, `vault.py` | Login. **Option C (the owner's decision, 20 Nov):** the MPIN and TOTP secret are stored locally, encrypted with Windows DPAPI, set by the owner at hidden prompts (`autologin-setup`), so the 08:45 task logs in unattended. Never typed or seen by Claude. `autologin-remove` deletes it. |
| `recorder.py`, `feed.py` | WebSocket live feed to journals. Reconnects by itself. |
| `history.py` | 5-minute history download, resumable, `--refetch` for gaps, `--from auto` probes depth. |
| `chain.py` | Option chain every 5 minutes, NIFTY and BANKNIFTY, nearest 2 expiries, ATM ± 20 strikes. Reads Kotak's short keys. Retries a failed snapshot every 30 s. |
| `nightly.py`, `quality.py` | 22:30 nightly 5-minute download for the liquid 100, checked against the bhavcopy, with quarantine. |
| `dryrun.py`, `preflight.py` | Checks only; no order code. |

**Kotak facts learned:**
- ₹0 brokerage through the API.
- SEBI's retail-algo rules (in full from 1 Apr 2026): **static IP whitelisting**, at most 10 orders a second, and market orders converted to protected limit orders.
- Kotak's API page still lists bracket and cover orders, while another note says they were discontinued. **Unresolved.**
- A new 10-minute NSE closing auction applies from **7 Dec 2026**. Check it before then.

---

## 19. Operations

**Supervisor (`python -m india_quant.ops session`)** starts and watches:
- the recorder;
- the main and shadow books;
- the daily engine;
- news;
- the option-chain recorder (09:15–15:30).

It restarts a dead book up to 5 times and stops by itself on NSE holidays and at 15:40. After the close it writes the session report (killed if it runs past 30 minutes, with output to a log file).

**Scheduled tasks (all DISABLED on 24 Nov):**

| time | task |
| --- | --- |
| 08:45 | INDIA QUANT session (`scripts/start_trading_day.ps1`) |
| 19:30 | SPAN margins |
| 21:30 | daily forward run (NSE end-of-day data into `../qdata`) |
| 22:30 | Kotak nightly |

**Alerts (B19):** a book stops, the feed is silent for 60 s, the disk is over 80 % full, or the nightly run is missed. They go to a Windows notification and `ops/alerts.jsonl`, and optionally to the ntfy phone app. Each fires once per condition.

**Commands:**
- `ops status` and `ops dashboard` (http://127.0.0.1:8765);
- `ops report --date D` (the evening report, leading with parity);
- `ops parity` (B20: live candles replayed through the research simulator and matched trade by trade);
- `ops verify` (the acceptance checks after the close);
- `ops freeze` / `freeze --check` (the code hash of the session).

**The handover runbook is `docs/OPERATING_WITHOUT_CLAUDE.md`.**

---

## 20. Live paper sessions

| date | what happened |
| --- | --- |
| **16 Nov** | First session. Started 10:06 (manual login), so opening-range strategies could not signal. The feed dropped 11 times (about 30 min, DNS). Fixes: supervisor, one-command start, kill switch for intraday books, shadow versioning. |
| **17 Nov** | **Not successful.** The PC was in standby until 08:55. The recorder ran perfectly: 57,929 frames, 346,767 ticks, 0 reconnects, delay 0.2–1.2 s. But a Windows `PermissionError` on replacing `telemetry.json` killed the main book (09:02) and the shadow book (10:30), and the supervisor died (~09:57). A sector-map defect refused all 14 shadow orders. A replay with fixed code: 9 signals, 13 orders, 10 fills. Led to the senior audit and the fix plan. |
| **20 Nov** | **First unattended session.** The 08:45 task and the stored login worked with nobody at the keyboard. Results: verify **43/43 match**; parity **8 of 9 signals** (the 9th fell in a feed outage); shadow book net **+₹453.85** (paper, plumbing probe, not evidence); 3,730 candles rebuilt with **0 differences**. Faults found and fixed after the close: a Windows status-read race, a false stale-candle alarm at 09:16, no telemetry during catch-up, the chain parser ignoring Kotak's short keys, 6 chain snapshots lost to DNS, an 82-minute session report, verify comparing lifetime counters. |
| **23 Nov** | **Missed:** the laptop did not wake for the 08:45 task. This is exactly why B18 (a cloud server) exists. |
| **24 Nov** | Paused by the owner. |

---

## 21. The senior audit and the fix plan

On 17 Nov a senior review (`docs/AUDIT_SENIOR_REVIEW_2026-11-17.md`) listed the system's weaknesses. Each claim was
re-checked (`docs/FIX_PLAN_2026-11-17.md`, part A): 12 audit errors were corrected, and every confirmed problem became a step.

| step | what | state |
| --- | --- | --- |
| 0.1–0.3 | audit errata, commit, trial count | done |
| B1 | portfolio simulator: one cash balance, ₹ equity curve, CAGR, drawdown, Sharpe, benchmarks; every cash strategy re-scored on ₹1 lakh (`research/PORTFOLIO_RESCORE.md`) | done |
| B2 | one limits file; 10 × 10 %; two sleeves | done |
| B3 | one intraday simulator; revision run | done |
| B4 | no default exits | done |
| B5 | Kotak cost schedule; contract-note reconciler | built; **secondary until a real contract note reconciles** |
| B6 | SEBI protection band | done for entries; **exits still fill unprotected** |
| B7 | small fixes (forward keys, test-only flag, spread tiers) | done |
| B8 | gate calibration → protocol v22 | done |
| B9 | momentum v2 | done: 3 SUSPENDED, 1 REJECTED |
| B10 | gap_and_go confirmatory | done: FAIL |
| B11 | post-results drift | NOT TESTABLE (needs a licensed archive) |
| B12 | retire losing intraday strategies | done |
| B13 | Kotak nightly + quality | built and scheduled; **a month of runs not yet accumulated** |
| B14 | option-chain recorder | done; running in the supervisor |
| B15 | exchange margins | done via NSE SPAN; records from 19 Nov |
| B16 | Kotak backtester cross-check | **2 of 5 trades; paused** |
| B17 | recorder and books decoupled | done |
| B18 | always-on cloud server in Mumbai | **not started (needs the owner's paid account)** |
| B19 | alerts | done (the phone push needs the owner's ntfy topic) |
| B20 | parity report | done |
| B21 | F&O policy | done |
| B22 | live order path | **not started, by design** (section 25) |

**Portfolio re-score highlights (B1, development period, live limits):**
- momentum_12_1: 13.3 % CAGR, 14.2 % max drawdown, Sharpe 1.12.
- NIFTYBEES over the same period: about 19 % CAGR.
- Every stop-based cash strategy made between −1.6 % and +2.6 % CAGR, because the caps left the money mostly idle (3–13 % invested).

---

## 22. Tests and evidence

- **1,230 test functions in 68 files.** Run with `python -m pytest -q` (about 20 minutes on an idle PC). The last full run passed before the 20 Nov fixes were committed.
- Standing tests include:
  - a book killed mid-journal ends with identical fills (B17);
  - the published status must match the experiment registry;
  - configs pass a schema;
  - every limit is read from one place.
- **Evidence folders:** `../ops/evidence-*`, `research/tester_validation/`, `research/reports/`, `docs/acceptance_2026-11-16/`.
- **Nothing has been independently verified** by a person other than the author (Claude, working for the owner). This is stated in `WORK_PROGRESS.md` and remains true.

---

## 23. What is completely done

1. The 14-skill pack for NSE, with tests and offline fixtures.
2. Official NSE data pipeline (cash, F&O, index, SPAN), validated, adjusted, nightly, in under 5 minutes a night.
3. Dated cost engine for Zerodha and Kotak plus statutory charges, reconciled against an independent reference.
4. Strategy library: 51 versions, 39 families, with locked fingerprints.
5. Research engine with a frozen, versioned protocol; a hash-chained experiment log; look-ahead, survivorship, cost, fill and options audits.
6. The gate itself tested on synthetic truth (nine studies plus a 1,200-run calibration).
7. A verdict for every testable strategy; 3 survivors (momentum v2) under forward test.
8. Portfolio simulator with rupee metrics and benchmarks.
9. Paper broker, risk engine, kill switch, immutable ledger, daily and intraday engines, shadow books, recovery from journals.
10. Kotak live feed, unattended login, 5-minute history, option-chain recorder, nightly quality checks.
11. News archive, classification and risk gate.
12. Supervisor, scheduled tasks, alerts, parity report, verify, freeze, dashboard, handover runbook.
13. One successful unattended live paper session (20 Nov).
14. Exchange-margin measurement from NSE SPAN.

---

## 24. What is left

| item | why it matters | how to finish |
| --- | --- | --- |
| **Forward test of momentum v2** (3–6 monthly rebalances; next 1 Dec 2026) | The only unbiased evidence; required before any approval | Re-enable the 21:30 daily run (or run `python -m india_quant.live daily --root ..\qdata` by hand). The tracker replays from qdata, so the paused days can be caught up later; NSE's archives keep old bhavcopies. Then `python -m india_quant.research.mom2_forward` after each rebalance. |
| **B18 always-on server** | The laptop missed 23 Nov; live algo orders need a static IP | Rent a small Linux VM in Mumbai (e.g. AWS ap-south-1, ~2 vCPU). Run the supervisor and nightly jobs under systemd. Its static IP is the one registered with Kotak. Needs the owner's account and payment. |
| **B16 cross-check** (3 of 5 trades left) | Confirms our option pricing; it already shows ~20 % optimism in condor credit | Finish trades 1, 3 and 5 in Kotak's Strategy Bot. Write `research/KOTAK_BACKTEST_CROSSCHECK.md`. Consider re-pricing hedge legs at a time-matched price instead of the day open. |
| **B13: a month of nightly Kotak data** | Proves the intraday data pipeline | Re-enable the 22:30 task for about 20 sessions. |
| **B5: a real Kotak contract note** | ₹0 API brokerage is unverified | `python -m india_quant.research.cost_check note FILE` on one real contract note (this needs one real trade, the owner's decision). |
| **B6 for exits** | A protected exit can rest unfilled; today exits fill unprotected | Exit manager support for a resting exit, with escalation. |
| **B15: a week of SPAN records** | Done criterion | Re-enable the 19:30 task (records exist for 19, 20 and 23 Nov). |
| **Closing auction from 7 Dec 2026** | Square-off timing could change | Read NSE's circular and adjust `square_off` and the paper broker if needed, before 7 Dec. |
| **Bracket/cover order status at Kotak** | Live order design | Ask Kotak, or read their current API docs. |
| **Options exercise/assignment STT** | Not modelled | Add a rule to the cost engine. |
| **B11 post-results drift** | Untestable on free data | Buy a licensed filings archive (owner's decision), or collect forward. |
| **Independent review** | Nothing has been checked by a second person | Have a quant or developer review the protocol, the cost engine and the momentum v2 records. |
| **Docker image** | Defined but never built | `docker compose build` once Docker Desktop runs. |
| **Disk space** | The disk was 84 % full on 19 Nov | Archive `../paper_intraday_shadow_replay*` and `../paper_intraday_recovery_proof` (~1 GB). Never delete qdata, market_history, market_feed or any ledger. |
| **B22 live path** | See next section | Only after it is earned. |

---

## 25. Real money

**Cleared for real money: nothing.** No strategy is PAPER_APPROVED, let alone live-approved.

**What stops it, in order:**

1. **No strategy has earned it.** The rule written on 17 Nov: pass the holdout under v22 **and** at least 3 months of forward paper trading whose fills match research (B20 parity). Momentum v2 has 3 weeks of forward data (−0.02 R, +0.45 R, −0.04 R, all open).
2. **No live order path exists** (B22, deliberately not built). It would need:
   - a static IP registered with Kotak (SEBI rule, which needs B18);
   - protected limit orders only (no true market orders under the algo rules);
   - an answer on bracket and cover orders;
   - a tiny starting size (e.g. ₹10,000) with a hard daily loss limit.
3. **The code lock.** `LIVE_TRADING_ENABLED = False` changes only by the owner's explicit written decision.
4. **Costs not verified on a real contract note** (B5).
5. **Momentum is a market-exposure strategy.** It held 38 % drawdowns in development. One stock carried much of the holdout. The deflated Sharpe cannot rule out luck after 313 trials.

**What SEBI's own studies say:**
- About 7 in 10 individual intraday cash traders lost money in FY23.
- About 91 % of individual F&O traders lost money in FY24.

The project's own intraday results agree.

**The realistic path, if the forward test is good:**
1. Keep momentum v2 paper trading monthly through at least Feb–May 2027.
2. If one family stays positive with parity inside its assumptions, the owner decides in writing to move it to PAPER_ACTIVE.
3. Build B18 and B22.
4. Start with a tiny size.

This describes the project's plan. It is not investment advice; a SEBI-registered adviser is the right person for advice.

---

## 26. The pause and how to restart

**Done on 24 Nov 2026 at the owner's request:**
- The four scheduled tasks are **disabled** (not deleted).
- The supervisor and dashboard processes are stopped. Nothing from INDIA QUANT runs.
- No Claude scheduled jobs exist.
- The B16 partial results are committed and pushed to branch `b16-kotak-crosscheck`. The main checkout is on `main`, level with GitHub.
- **Nothing was deleted.** Data, ledgers and the stored Kotak login remain.

**To remove the stored Kotak login:**

```powershell
python -m india_quant.broker.kotak autologin-remove
```

**To restart:**

```powershell
Get-ScheduledTask -TaskName "INDIA QUANT*" | Enable-ScheduledTask
```

```powershell
python -m india_quant.live daily --root ..\qdata
```

```powershell
python -m india_quant.broker.kotak autologin-test
```

Then follow `docs/OPERATING_WITHOUT_CLAUDE.md`. Run the tests (`python -m pytest -q`) and `python -m india_quant.ops freeze` after any code change, and never change code during 09:00–15:40.

---

## 27. Where everything is

| path | contents |
| --- | --- |
| `README.md` | the skill pack, the go-live gate, the first backtests |
| `trader-*/` | the 14 skills |
| `india_quant/` | the system (section 5) |
| `config/` | every rule and limit, dated and sourced |
| `research/experiments.jsonl` | every run, hash-chained (354 records) |
| `research/strategy_status.json`, `LEADERBOARD.md`, `METRICS.md` | statuses, standings, 30 metrics per strategy |
| `research/PREREGISTRATION*.md` | rules written before each test |
| `research/*RESULTS*.md`, `research/reports/` | results per phase and per stage |
| `research/PORTFOLIO_RESCORE.md`, `GATE_CALIBRATION.md`, `TRIALS.md` | B1, B8, trial count |
| `research/MOMENTUM_V2_RESULTS.md`, `MOMENTUM_V2_FORWARD.md` | the survivors |
| `research/SPAN_MARGINS.md`, `KOTAK_DATA_QUALITY.md` | B15, B13 |
| `research/tester_validation/` | the tests of the tester |
| `docs/VALIDATION_PROTOCOL.md` | the protocol, with every version's reason |
| `docs/FIX_PLAN_2026-11-17.md`, `AUDIT_SENIOR_REVIEW_2026-11-17.md` | the audit and the plan |
| `docs/OPERATING_WITHOUT_CLAUDE.md` | how to run it alone |
| `docs/SESSION_REPORT_2026-11-17.md`, `RECOVERY_2026-11-16.md`, `ACCEPTANCE_REPORT_2026-11-16.md` | live sessions |
| `docs/KOTAK_API_CAPABILITIES.md`, `MARKET_FEED.md`, `INTRADAY.md`, `PAPER_ENGINE.md`, `PAPER_BROKER.md` | how the pieces work |
| `docs/completion/WHY_STRATEGIES_FAILED.md` | the failures grouped by cause |
| `WORK_PROGRESS.md`, `DECISIONS.md` | working log and decisions |
| `tests/` | 1,230 tests |
| `../qdata` | NSE data (do not delete) |
| `../market_history`, `../market_feed` | Kotak history and live journals (do not delete) |
| `../paper_*`, `../ops` | paper ledgers, reports, alerts, evidence |
