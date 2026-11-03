# Index futures (Phase 4)

These four strategies and their judging rules were written and committed on
2026-11-03, **before any of them was run**:

- protocol v3, `futures` section of `config/research/protocol.json`;
- strategy fingerprints in `research/strategy_lock.json`.

Judging is the same staged process as Phase 3
(`docs/VALIDATION_PROTOCOL.md`): development, validation, and a holdout used
once per version. The development period is 2020-07-01 to 2025-10-31, the
holdout 2025-11-01 to 2026-10-30.

```
python -m india_quant.futures extract --root ../qdata       # validated fo days -> processed/futidx.parquet
python -m india_quant.research pipeline --root ../qdata     # adds the futures strategies
```

## Data and the continuous series

- **Source.** NSE F&O bhavcopies, FUTIDX rows that traded (contracts > 0),
  2019-07-01 onward. The first year is warm-up only: costs are sourced from
  2020-07-01.
- **Instruments.** NIFTY, BANKNIFTY, FINNIFTY (futures from January 2021)
  and MIDCPNIFTY (from January 2022), each from its own first contract.
  NIFTYNXT50 is left out: its futures barely trade.
- **Roll.** Hold the nearest-expiry contract that traded and has more than 3
  weekdays to expiry, and roll at the close of the last session before that.
  Expiry dates are published in advance, so the rule is causal. It follows
  NSE's expiry changes (Thursday to the last Tuesday in 2025) from the files
  themselves.
- **Back-adjustment.** Each earlier contract segment is shifted by the gap
  between the old and new contract on the roll day ("Panama", difference
  method). A day's change in the series is then always one real contract's
  change, so P&L in points equals the real P&L of rolling at the close.
- **What features may use.** The adjusted level depends on later rolls. So
  every feature must be one a constant shift cannot change: point
  differences, comparisons with averages and channels, RSI, ATR, and the
  calendar. `tests/test_futures.py` rebuilds the series on truncated data and
  on a shifted copy, and requires identical signals.

## Execution (india_quant/futures/sim.py)

- **Size.** One lot, long or short.
- **Entry.** At the next open, with 2 bps slippage against you per fill.
- **Stop.** Rounded onto the 0.05 tick, away from the entry. An open through
  the stop fills at the open; a bar touching both stop and target counts as
  the stop.
- **Rolls.** A position held over a roll day's close pays two more orders
  (close the old contract, open the new) at the real contract prices, each
  with slippage.
- **Costs.** Dated Zerodha/NSE futures charges per order: ₹20 brokerage,
  STT on the sell side (0.01 % to 0.0125 % to 0.02 % to 0.05 % over the
  years), exchange and SEBI fees, stamp duty on the buy side, GST.
- **Lot.** NSE's lot from the file where it has one (from 2024-07-05).
  Before that, a lot worth ₹5 lakh (SEBI's minimum contract value then) is
  assumed. Only the ₹20 brokerage depends on it, and a small contract makes
  that a larger share, so the assumption errs towards higher costs.
- **What R means here.** R is the points risked to the stop. Results do not
  depend on account size. One NIFTY lot is worth about ₹15 lakh and needs
  roughly ₹1.5–2 lakh of margin, which a small account cannot carry. These
  results do not change that.

## The strategies

| id | idea | rules (base) | source |
| --- | --- | --- | --- |
| fut_tsmom | time-series momentum | first session of each month: long if higher than 252 sessions ago, short if lower; held to the next rebalance; stop 3 × ATR(20) | Moskowitz, Ooi, Pedersen (2012) |
| fut_donchian | channel breakout | close beyond the 55-session high/low; exit on the opposite 20-session channel; stop 2 × ATR(20) | Donchian; Turtle System 2 (Faith, 2007) |
| fut_rsi2 | short-term reversion with the trend | long: above the 200-day and RSI(2) < 10; short: below and RSI(2) > 90; exit across the 5-day average or after 10 sessions; stop 2.5 × ATR(14) | Connors and Alvarez (2008), short side symmetric |
| fut_turn_of_month | calendar effect, long only | buy the third-last weekday of the month; hold 6 sessions; stop 2 × ATR(14) | Lakonishok and Smidt (1988); Ariel (1987) |

## Gates (futures section of the protocol)

The futures gates differ from the cash ones only where the futures setup
requires it:

- **Fewer trades.** At least 100 trades in development and 15 in the
  holdout. Four instruments cannot produce cash-equity trade counts.
- **Breadth by instrument.** The breadth check is average net R > 0 on NIFTY
  and on BANKNIFTY separately.
- **Concentration by trade.** Average net R must stay > 0 without the 5 best
  trades, rather than without the 5 best stocks.
- **Stress levels.** Costs ×2 and slippage 5 bps (10 bps reported only).
  Index futures are the most liquid contracts in India, so 2 bps is the base.

**Grids** (3 × 3 around the base, pre-registered):

| strategy | parameter 1 | parameter 2 |
| --- | --- | --- |
| fut_tsmom | lookback 63 / 126 / **252** | atr_stop 2 / **3** / 4 |
| fut_donchian | entry_n 20 / **55** / 100 | exit_n 10 / **20** / 40 |
| fut_rsi2 | rsi_below 5 / **10** / 15 | atr_stop 1.5 / **2.5** / 3.5 |
| fut_turn_of_month | days_before 2 / **3** / 4 | days_after 2 / **3** / 4 |

## Known limits

- **Few independent instruments.** The four indices are highly correlated,
  so the statistics are weaker than the trade counts suggest.
- **End-of-day data only.** Fills at the open and the stop are modelled, and
  no bid/ask history exists.
- **Short positions need margin, not borrowing.** The engine treats a short
  as the mirror of a long. Margin calls and peak-margin rules are not
  modelled (Phase 6).
