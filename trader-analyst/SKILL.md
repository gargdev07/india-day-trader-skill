---
name: trader-analyst
description: >-
  Earnings Analyst for Indian companies. Reads quarterly results (filed with
  NSE / BSE under SEBI's LODR rules) from the company's public Screener.in
  page and sums up what changed: sales, operating profit and margin, net
  profit and EPS, quarter by quarter, in Rs crore, with growth against the
  quarter before (QoQ) and the same quarter a year earlier (YoY), the last
  four quarters' totals, and plain flags (a loss, other income propping up
  profit, how to read a bank). Consolidated figures by default, standalone
  on request. Use when the user says "how were RELIANCE's results", "Q2
  results", "quarterly results", "did TCS beat", "what changed this
  quarter", "earnings", "profit growth", "compare INFY and TCS", or before a
  trade in a stock that reports soon.
argument-hint: "[NSE symbols]"
---

# trader-analyst

A day trade is in and out before the close, but a results announcement can
gap a stock past any stop. This skill reads the numbers a company filed and
says, in plain sentences, what moved. It never says whether a stock is a buy.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/facts.py" RELIANCE
python3 "${CLAUDE_SKILL_DIR}/facts.py" RELIANCE TCS --quarters 8
python3 "${CLAUDE_SKILL_DIR}/facts.py" HDFCBANK --standalone
python3 "${CLAUDE_SKILL_DIR}/facts.py" RELIANCE --json
python3 "${CLAUDE_SKILL_DIR}/facts.py" RELIANCE TCS INFY --metrics trader/metrics.json
```

## What it reads and writes

| source / file | what |
| --- | --- |
| `screener.in/company/<SYMBOL>/consolidated/` | the Quarterly Results table, Rs crore (1 crore = 10 million); one request per company, a second apart. Screener's robots.txt allows these pages |
| `screener.in/company/<SYMBOL>/` | standalone figures (`--standalone`, or automatically when a company has no consolidated accounts) |
| `trader/metrics.json` | with `--metrics`: one row per company (TTM sales, net profit and EPS, YoY growth, margins), merged by symbol |

## How to read it

- **Columns** are quarter ends (Sep 2026, Jun 2026, ...). India's fiscal
  year runs April to March: Sep 2026 is Q2 FY27.
- **YoY** compares a quarter with the same quarter a year before (four
  columns back); **QoQ** with the quarter before. Many Indian businesses are
  seasonal (festive quarters, monsoon, year-end), so YoY is usually the
  fairer comparison. A missing column is blank, never guessed.
- **OPM** is operating profit over sales. **Last four quarters** are summed
  when all four are on the page.
- **Flags.** A loss. Other income at a quarter or more of profit before tax
  (read what it is before calling the profit operating). For banks and NBFCs
  "sales" is interest earned and "op profit" is Screener's financing profit
  (after interest paid and provisions, often negative): read net profit,
  then NII, NIM and asset quality (GNPA / NNPA) in the results filing.
- **Results season.** Q1 (April to June) results come in July and August,
  Q2 in October and November, Q3 in January and February, Q4 with the full
  year in April and May. The board-meeting date is announced on NSE days
  ahead: `/trader-news` shows it.

## Steps

1. Run `facts.py SYMBOL`. Read the table and the "Latest quarter" lines back
   in plain words: what grew, what shrank, by how much, against what.
2. If the results are this week, say so before any trade: an intraday trade
   should be out before the announcement (often after market hours).
3. For anything that matters, open the results filing on nseindia.com (the
   record) rather than relying on Screener's summary, and say which you used.

## Example: Reliance, Sep 2026 quarter (live, consolidated)

```
quarter        sales      yoy  op profit    OPM net profit      yoy      EPS
Sep 2025     254,623   +10.0%     45,885    18%     22,092   +14.3%    13.42
...
Sep 2026     330,601   +29.8%     56,616    17%     29,550   +33.8%    18.88
Last four quarters: sales Rs 1,199,033 cr, net profit Rs 95,625 cr, EPS Rs 60.68.
Latest quarter (Sep 2026):
  Sales +29.8% vs the same quarter last year, +6.8% vs the quarter before.
  Net profit +33.8% vs the same quarter last year, +27.4% vs the quarter before.
  Operating margin narrowed 1.0 points year on year (18.0% to 17.0%).
```

## Rules

- Numbers only, from the page. Never estimate a quarter, never forecast the
  next one, never call a result "good" or "bad": say what changed.
- Say the basis (consolidated or standalone) and the source with every
  number. Screener is a summary; the exchange filing is the record.
- No buy, sell or hold. A strong quarter is not a reason to trade.

## What it never does

It never places or sizes an order, never says what a stock is worth, and
never fetches more than one page per company per run.

## Safety

- Education and tooling, not financial advice. A PASS is a rules check, not a recommendation.
- Nothing in this pack places an order except trader-broker, after trader-risk passes that exact order
  and the user types an explicit yes for it and clicks Allow once on Claude's card.
