# Paper broker and risk engine (Phase 6)

The only execution environment in this project. `india_quant/paper` and
`india_quant/risk` contain no network code (a test parses every import to check
this), and the broker refuses to start unless the live-trading lock is off. An
order placed here cannot reach a broker or an exchange.

```
python -m india_quant.paper init --capital 100000 --db paper.sqlite
python -m india_quant.paper status --db paper.sqlite
python -m india_quant.paper verify --db paper.sqlite
python -m india_quant.paper kill --reason "..." --db paper.sqlite
python -m india_quant.paper reset --reason "..." --db paper.sqlite
python -m india_quant.paper backup --to copy.sqlite --db paper.sqlite
python research/paper_e2e_phase6.py --root ../qdata
```

**No strategy can use it yet.** Only a strategy with status PAPER_APPROVED or
PAPER_ACTIVE may place orders, and none has one. Orders marked `manual` are
allowed, for practice and for testing the system.

**Not connected yet.** Nothing feeds it live quotes, and the `trader-broker`
skill does not use it. It is driven through its Python interface. Live quotes
and the dashboard belong to later phases.

## How state works

Every change is an event written to an append-only, hash-chained SQLite ledger
**before** it takes effect, and state is only ever a replay of those events. A
crash cannot leave the two apart, and a restart recovers exactly.

- Triggers refuse UPDATE and DELETE on events.
- Each event stores the hash of the one before, so an edit made around the
  triggers is found when the ledger is opened, and the broker refuses to start.
- If a ledger write fails, the broker halts until restarted. Nothing further is
  accepted or filled, because nothing could be recorded.
- Quotes are not part of the replayed state. After a restart there are no marks,
  equity is unknown, and new risk is rejected until fresh quotes arrive.

## Fills (conservative by design)

| case | rule |
| --- | --- |
| latency | an order only sees quotes 500 ms after it was placed or modified |
| market | the far side of the book plus slippage, rounded on the tick against you |
| marketable limit | as a market order, capped at the limit |
| resting limit | fills only when the market trades **through** its price, never on a touch, at its price, for 2 % of what traded since the last quote |
| stop | becomes a market order at its trigger; a gap fills at the worse market price |
| size | 10 % of the displayed size or volume, in whole lots; with neither known, **nothing fills** |
| no book in the quote | the spread is modelled from config, and the fill says so |
| price band | nothing fills beyond it |

These percentages are assumptions in `config/paper/execution.json`, not
measurements. No free bid/ask history exists to calibrate them.

Costs come from `india_quant.costs`, dated. Brokerage is per order, so a partial
fill does not pay ₹20 again. All orders are DAY orders. MIS (intraday) positions
are squared off from 15:15 on the next fresh quote; **a square-off with no fresh
quote is recorded as an error, and no fill is invented.**

## The risk engine (`india_quant/risk/engine.py`)

It is pure and deterministic, reads nothing but the view it is given, and is
independent of any AI model. **It rejects by default:** an input it needs that
is missing or stale is itself a rejection.

| area | check (defaults in `config/risk/limits.json`) |
| --- | --- |
| each trade | a stop is required (long options risk their premium); risk ≤ 1 % of capital |
| whole portfolio | open risk ≤ 3 %, correlated group ≤ 2 %, sector ≤ 30 %, gross exposure ≤ 100 %, futures notional ≤ 100 %, 5 open positions, working entry orders included |
| losses | today ≤ 2 %, this week ≤ 4 %, drawdown ≤ 10 %, 6 losses in a row |
| options | net delta and vega limits from Black-76; no underlying or implied volatility means rejection |
| short options | a covering long must already be held; a naked short is refused; selling the long while the short is open is refused too |
| cash | margin, and a 10 % cash buffer |
| data | quote ≤ 10 s old, feed silent ≤ 60 s, equity must be computable from fresh marks |
| liquidity | order ≤ 5 % of volume or displayed size |
| strategy | must be approved and not suspended; suspended after 4 losses in a row |

**Getting out is never blocked.** An order that only reduces a position passes
every limit, the kill switch included. Whether it fills still depends on a fresh
quote.

**The kill switch** stops all new risk and cancels working entries. It trips on
its own at the daily loss, drawdown and losing-streak limits, or by hand. It
survives restarts and needs a written reason to reset. `flatten` sends closing
orders for everything.

Sizing helpers: `size_by_risk` and `size_by_volatility`, in whole lots. On a small
account they often return zero, and that is the right answer: a NIFTY lot does not
fit a small account, and the test suite checks a ₹3,000 account is refused.

## Tests

`tests/test_paper.py` covers the directive's failure list: missing data, stale
quotes, disconnected feeds, duplicates, partial fills, rejections, database
interruptions and invalid contracts. It also runs randomized sessions that check
the accounting identity and that replay reproduces live state exactly.

`research/paper_e2e_phase6.py` runs real NSE prices through all of it. It checks
plumbing only, and its profit or loss is not evidence of anything.

## Not built or not modelled

- **Risk-parity sizing research** from the directive is not done.
- **Random rejections and random latency:** rejections are injected by tests,
  and latency is fixed.
- **Exercise STT** on options held to expiry is not modelled. The research
  strategies exit before expiry.
- **Dividends and stock corporate actions** on open paper positions.
- **Peak-margin rules:** margin percentages are simple assumptions, not SPAN.
- **F&O ban lists and instrument eligibility:** contracts are validated for form
  and expiry, not against a current exchange master.

## A mistake to record

The first end-to-end run of this check used prices from June to October 2026,
which lie **inside the holdout year**, under a docstring that wrongly called them
holdout-free. It ran a fixed manual buy-Monday, sell-Friday rule, not a registered
strategy, and no strategy or threshold was changed by it. What it showed was
pass/fail checks, order counts and total costs, plus the size of one day's loss in
a kill-switch message. No holdout run is recorded for any strategy. The check now
uses June to October 2025, inside the development period.
