---
name: trader-flows
description: >-
  Smart-Money Flows for Indian markets: who is buying and selling. Reads
  NSE's bulk and block deals (a fund, an FPI or a promoter moving big blocks
  of a stock, with the client's name, side, quantity, price and Rs crore
  value), FPI (foreign investor) cash-market flows from NSDL, FII / DII /
  Pro / Client positioning in index futures and options from NSE's
  participant-wise open interest (net long or short, day-over-day change),
  and promoter / acquirer filings under SEBI's takeover code (Regulation 29)
  plus NSE's insider-trading (PIT) feed. Replaces the US pack's Pelosi
  tracker. Use when the user says "bulk deals", "block deals", "who bought
  SWIGGY", "FII data", "FII DII", "what are FIIs doing", "FII long short",
  "participant OI", "promoter buying", "insider trading", "SAST", "smart
  money", or before a trade in a stock that showed up in a deal.
argument-hint: "[deals | fii | sast] [--symbols ...]"
---

# trader-flows

Big money leaves footprints in India: the exchanges publish every bulk and
block deal by name, NSDL publishes foreign investors' daily flows, and NSE
publishes how FIIs, DIIs, proprietary desks and clients are positioned in
derivatives. This skill reads those public files and says what they show.
They are disclosed after the fact. A fund's buy is a lead to read, never a
signal to copy.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/flows.py" deals                            # bulk + block deals, last session
python3 "${CLAUDE_SKILL_DIR}/flows.py" deals --symbols SWIGGY,INFY      # or --watchlist trader/watchlist.json
python3 "${CLAUDE_SKILL_DIR}/flows.py" deals --min-cr 50 --kind block   # block deals of Rs 50 crore or more
python3 "${CLAUDE_SKILL_DIR}/flows.py" fii                              # FPI cash + FII/DII/Pro/Client positioning
python3 "${CLAUDE_SKILL_DIR}/flows.py" fii --days 10
python3 "${CLAUDE_SKILL_DIR}/flows.py" sast --hours 72                  # Reg 29 + insider filings
python3 "${CLAUDE_SKILL_DIR}/flows.py" sast --watchlist trader/watchlist.json
```

`--json` on every command, `--offline DIR` to read saved files, `--now
"2026-10-30 18:00"` (IST) to pin the clock. Exit code 0 when something was
found, 1 when nothing was or it could not run.

## Sources (all plain public files, no login, no bot checks)

| command | source | what |
| --- | --- | --- |
| `deals` | `nsearchives.nseindia.com/content/equities/bulk.csv`, `block.csv` | last session's deals. Bulk: one client trading over 0.5% of a company's shares in a day. Block: a single trade of Rs 10 crore or more in the block windows (8:45-9:00 and 2:05-2:20 IST) |
| `fii` | `fpi.nsdl.co.in/web/Reports/Latest.aspx` | FPI gross purchases, sales and net investment in equity via the exchanges, Rs crore, latest reported day |
| `fii` | `nsearchives.nseindia.com/content/nsccl/fao_participant_oi_DDMMYYYY.csv` | per session: long and short contracts of FII, DII, Pro and Client in index futures, index options and stock futures |
| `sast` | `nsearchives.nseindia.com/content/RSS/Sast_Regulation29.xml` | SEBI takeover-code disclosures: an acquirer (often the promoter group) crossing or moving around 5% holdings |
| `sast` | `nsearchives.nseindia.com/content/RSS/Insider_Trading.xml` | SEBI PIT insider disclosures. This feed is not always current: the tool prints its newest date and flags it STALE |

Not here, on purpose: NSE's provisional FII/DII cash numbers and its full
insider-trading database sit behind a bot check on nseindia.com. The tool
does not try to get around it; look those up on the site.

Company names for `sast` (and `deals` by symbol) come from
`trader/universe.txt` (`/trader-scanner universe`).

## How to read it

- **Deals.** A trade that is both a block and a bulk deal is listed once
  (`block+bulk`). "Net by stock" is buys minus sells within these deals
  only: when a promoter or an early investor sells a block and funds buy it,
  the net is near zero, and the story is who sold and who bought.
- **FPI cash.** Net buy or sell in Rs crore for one day. One day is noise; a
  run of days in one direction is the story.
- **Index futures positioning.** Net = long minus short contracts; the long
  % is long / (long + short). FIIs long under about 30% of their index
  futures is a heavily short book, and a short book can unwind fast. Clients
  (retail) are often on the other side. Index options are reported as net
  calls and net puts: long puts can be hedges, not bets.
- **Reg 29 and insider filings.** The filing is the record; open the PDF or
  ZIP before saying what was bought or sold, by whom, and how much.

## Steps

1. Run the command that fits the question. For a trade candidate:
   `deals --symbols SYMBOL` and `sast --symbols SYMBOL`.
2. Say what the files show, with the date and the source: who, what side,
   how much, in Rs crore. Say when a file is stale or missing.
3. Tie it to the trade only as context: "a ₹980 crore block sold by an early
   investor yesterday; supply can weigh on the stock". Never "follow the FIIs".

## Example: Friday Oct 30 2026 (live)

```
python3 flows.py deals --symbols SWIGGY
NSE bulk and block deals, 30-OCT-2026: 98 deals, 10 shown.
  block+bulk SWIGGY       SELL   54,347,662 @     180.65  Rs    981.8 cr  TENCENT CLOUD EUROPE B.V.
  block+bulk SWIGGY       BUY    23,740,000 @     180.65  Rs    428.9 cr  SOCIETE GENERALE
  block      SWIGGY       BUY    13,190,000 @     180.65  Rs    238.3 cr  MORGAN STANLEY ASIA SINGAPORE PTE
  ...
Net by stock (buys minus sells in these deals, Rs crore):
  SWIGGY             0.0  (bought 981.8, sold 981.8)

python3 flows.py fii --days 4
FPI cash, equity via the exchanges (NSDL, 30-Oct-2026): bought Rs 13,626.0 cr, sold Rs 14,438.8 cr, net SELL Rs 812.7 cr.
Index futures positioning (contracts; net = long - short; chg = vs the session before):
  2026-10-30  FII -240753 (11.1%)  -2730    DII +40523  -138    Client +186988  -5904
```

Read: Tencent sold a ₹982 crore block of Swiggy, and foreign banks and
Indian funds took all of it at ₹180.65. FPIs sold ₹813 crore of Indian
equities net that day, and FIIs hold only 11% of their index futures long:
a heavily short book.

## Rules

- Every number from the file, with its date. Never extrapolate a flow.
- Flows explain the past; they do not predict the next day. Say it once.
- A name on a list is not a recommendation. Never tell the user to copy a
  fund, an FII or a promoter.

## What it never does

It never places or sizes an order, never scrapes past a bot check, and
never presents a stale feed as current.

## Safety

- Education and tooling, not financial advice.
- Nothing in this pack places an order except trader-broker, after trader-risk passes that exact order
  and the user types an explicit yes for it and clicks Allow once on Claude's card.
