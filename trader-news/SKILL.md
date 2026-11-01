---
name: trader-news
description: >-
  News Monitor for Indian stocks. Tracks breaking news on every NSE stock you
  watch and flags what moves it: India headlines per company (Google News,
  India edition), every filing the company makes with NSE (results, board
  meeting outcomes, acquisitions, resignations, credit ratings, orders won)
  and how far each stock is from yesterday's close. Shows only what is new
  since the last check, newest first, in IST, tags each item (earnings,
  analyst, deal, circuit, SEBI / RBI, macro...) and never repeats one. Use
  when the user says "any news on RELIANCE", "why is this moving", "what's the
  news on my watchlist", "morning briefing", "pre-market news", "monitor the
  news", "did anything break", "check the NSE announcements", or after
  /trader-scanner finds setups.
argument-hint: "[NSE symbols]"
---

# trader-news

A chart can look perfect and still be about to gap on a results date, a
SEBI order or a block deal. Before a setup becomes a trade, this skill reads
the two feeds that carry those first, for every stock on the watchlist, and
tells you only what is new. It also prints how far each stock has moved
today, so a headline and a move sit side by side.

Tool in this folder (standard library Python, no keys):

```bash
python3 "${CLAUDE_SKILL_DIR}/news.py"                               # watchlist + plan + portfolio
python3 "${CLAUDE_SKILL_DIR}/news.py" --tickers RELIANCE "M&M" --hours 12
python3 "${CLAUDE_SKILL_DIR}/news.py" --no-filings --json
```

## What it reads and writes

| file / feed | what |
| --- | --- |
| `--tickers`, else `trader/watchlist.json` | the scanner's hits (trader-scanner) |
| `trader/plan.json` | the trade you are planning (trader-exit) |
| `trader/portfolio.json` | what you hold (trader-broker records fills there) |
| `trader/universe.txt` | company names (trader-scanner universe); Yahoo's `longName` fills a gap |
| Google News RSS, India edition | `news.google.com/rss/search?q="Reliance Industries" when:2d&hl=en-IN&gl=IN`, the newest 8 per ticker (`--per-ticker`) |
| NSE announcements RSS | `nsearchives.nseindia.com/content/RSS/Online_announcements.xml`: every company's latest filings, one request for all tickers, matched by company name |
| Yahoo Finance chart endpoint | the last price against yesterday's close (`RELIANCE.NS`, unofficial, can lag) |
| `trader/state/news.json` | what has been shown (kept 30 days) |

Headlines and filings are matched by company name, so a ticker without a
name gets a note instead of headlines: run `/trader-scanner universe` once.
NSE's announcements feed holds only the latest filings (about a hundred), so
run it during the day rather than once a week.

## The trusted-news gate (before any entry)

```bash
python3 "${CLAUDE_SKILL_DIR}/news.py" --gate --tickers BAJAJ-AUTO      # -> trader/newsgate.json
```

`--gate` reads only trusted sources and gives each ticker one verdict:

- **Trusted:** NSE's own filings, board-meeting notices and bulk / block
  deal files, plus headlines from Reuters, Bloomberg, PTI, The Economic
  Times / ET Now, Mint, Business Standard, BusinessLine, The Hindu,
  Financial Express, Moneycontrol, CNBC TV18, NDTV Profit, BQ Prime,
  Hindustan Times and Times of India. Every other publisher is ignored and
  counted. Set `"trusted_sources"` in `trader/config.json` to change the list.
- **BLOCK:** a red flag from a trusted source in the last 48 hours (a SEBI
  order or ban, fraud, default, insolvency or NCLT, a raid or ED probe, ASM
  / GSM, a suspension or delisting, a CEO / CFO / MD / auditor resignation,
  a credit-rating downgrade, invoked pledges), or a board meeting on results
  today or tomorrow.
- **CAUTION:** an important NSE filing, results, a deal or a management
  change in trusted news, a board meeting within 3 days, an NSE bulk or
  block deal of ₹10 crore or more, or a move of 3 % with no trusted story.
- **CLEAR:** none of those. CLEAR means no trusted source raised a flag. It
  is not a reason to trade.

With `"require_news_gate": true` (the example config), trader-risk BLOCKS
an entry with no gate verdict from today or with a BLOCK verdict, and shows
CAUTION as a warning. Run the gate after `/trader-entry` triggers and before
`/trader-budget`. The gate is live only: free sources do not keep enough
history to backtest it.

Example, Sunday Nov 1 2026 (live): SWIGGY CAUTION (NSE block deals: Tencent
sold ₹982 crore, Societe Generale bought ₹429 crore), SAGILITY CAUTION
(Moneycontrol: promoter sold 12 %), RELIANCE CAUTION (Mint: Q2 results
coverage), M&M, HDFCBANK, QUESS CLEAR.

## The rules

- **Headlines are leads, not facts.** Before telling the user something
  happened, open the story or the filing PDF and read it. Quote the source
  and link it. Never summarise a paywalled story you could not read: say so.
- **Filings beat headlines.** If an NSE filing and a headline disagree, the
  filing is what the company told the exchange.
- **Say what it touches.** Every item lists the tickers it touches and its
  tags: earnings, analyst, legal (SEBI, ED, NCLT, CCI), deal, capital
  (dividend, buyback, bonus, split, QIP, block deal), people, risk, halt
  (circuit, ASM / GSM), regulatory (SEBI, RBI, USFDA, licences), macro (RBI
  policy, inflation, FII flows, rupee, crude, GST). Filings marked `!` have a
  subject that can move the stock the same day: results, a board meeting
  outcome, an acquisition or merger, a resignation, a credit rating, a
  default or insolvency, a search or penalty, a buyback, bonus, split or
  dividend, a fund raise, a delisting or suspension.
- **MOVING** marks a stock 3 % or more from yesterday's close (`--move-pct`).
  A move with no headline is worth saying out loud too.
- **No predictions.** Report what was published and how far the price is from
  yesterday's close. Never say what the stock will do next.

## Steps

1. Run the check: `python3 "${CLAUDE_SKILL_DIR}/news.py"`. Exit code 1 means
   nothing new. `--all` shows items already seen, `--json` gives everything
   machine readable, `--dry-run` leaves the state alone.
2. Read the items that matter: every `!` filing, anything tagged earnings,
   halt, legal, regulatory or risk, and every MOVING ticker first.
3. Write a short brief, per ticker: what happened, the source and link, the
   move, and one line on why it matters to the setup (for example "results
   are on Tuesday after the close: an intraday trade is out before them").
4. If a story changes the picture, say so before `/trader-entry` and
   `/trader-exit`: a results date inside the trade, a circuit, an ASM
   listing, a block deal. Never act on a headline alone.

During the session: `/loop 15m /trader-news`, or a scheduled task each
morning before 9:15 AM IST.

## Example: Sunday Nov 1 2026, live

```
python3 news.py --tickers RELIANCE "M&M" QUESS --hours 48 --dry-run
M&M        ₹2,840.30 -1.72% vs yesterday's close ₹2,890.00 at 15:28 IST
QUESS      ₹306.00 -5.72% vs yesterday's close ₹324.55 at 15:29 IST  MOVING
RELIANCE   ₹1,164.90 -0.21% vs yesterday's close ₹1,167.40 at 15:28 IST

  2026-11-01 14:27 IST  QUESS       NSE filing       Quess: Copy of Newspaper Publication
  2026-11-01 13:08 IST  M&M         Moneycontrol.com M&M's October vehicle sales hit record 1.31 lakh units, exports jump 77%
  2026-11-01 11:11 IST  RELIANCE    ET Now           RIL share price: ... Nuvama retains BUY rating, revises target price
      tags: analyst
```

The brief: "M&M reported record October auto sales on Sunday; Monday's open
can gap on it. QUESS fell 5.7 % on Friday; its only filing since is a
newspaper notice, so the move has no filing behind it yet. Reliance: a
broker note, no filing." When a ticker has no news, say so rather than
padding the brief.

## What it never does

- Never invents or embellishes a story, a quote or a number.
- Never trades on news, and never tells the user to buy or sell because of a
  headline.
- Never hammers a server: one request per feed per ticker and a pause
  between calls. Google's feed is for personal reading; keep it that way.

## Safety

Education and tooling, not financial advice. This skill only reads and
reports. Nothing places an order except `/trader-broker`, after
`/trader-risk` passes and the user types an explicit yes for that order.
