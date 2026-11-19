# Index futures (Phase 4)

These four strategies and their judging rules were written and committed on
2026-11-03, and the data rules amended on 2026-11-04, **before any of them was
run**:

- protocol v4, `futures` section of `config/research/protocol.json`;
- strategy fingerprints in `research/strategy_lock.json`.

Judging is the same staged process as Phase 3
(`docs/VALIDATION_PROTOCOL.md`): development, validation, and a holdout used
once per version. The development period is 2020-07-01 to 2025-10-31, the
holdout 2025-11-01 to 2026-10-30.

```
python -m india_quant.futures extract --root ../qdata       # validated fo days -> processed/futidx.parquet
python -m india_quant.research pipeline --root ../qdata     # adds the futures strategies
```

## Deployment policy (fix plan B21, 19 Nov 2026)

F&O is **research and forward tracking only**. Results are reported in R per lot. No F&O structure trades in a paper
book, and none can reach the broker, until **all three** hold for that structure:

1. **Capital:** the account's capital is at least 3 x the structure's real margin, the SPAN plus exposure figure Kotak's
   `check-margin` returns (fix plan B15), never the simulator's estimate.
2. **Evidence:** the strategy version passes protocol v22's gates (v23 changed only grids) and its holdout.
3. **Cross-check:** Kotak's own backtesting tool agrees with our gross P&L per trade to within 10 % of premium on the
   five structures chosen for fix plan B16.

Today none holds. B15 and B16 need the user's logged-in session. The dashboard shows every F&O strategy as "RESEARCH
ONLY", with this reason.

## Data and the continuous series

- **Source.** NSE F&O bhavcopies, all listed FUTIDX rows, 2019-07-01 onward.
  The first year is warm-up only: costs are sourced from 2020-07-01.
- **Instruments: NIFTY and BANKNIFTY only**, chosen on liquidity before any
  strategy ran. The rule: a median of at least 10,000 near-month contracts a
  day and no no-trade day in the development period.

  | instrument | median near-month contracts a day | no-trade days | included |
  | --- | --- | --- | --- |
  | NIFTY | 138,552 | 0 | yes |
  | BANKNIFTY | 138,987 | 0 | yes |
  | FINNIFTY | 526 | 0 | no |
  | MIDCPNIFTY | 3,102 (2 a day in 2022) | 158 | no |

  Slippage of 2 bps would be fiction on the two that fail, and MIDCPNIFTY's
  months sometimes never trade on the same day, so it cannot always be rolled.
- **What a contract is.** A contract is its calendar month, and its row is
  that month's last listed expiry. NSE sometimes re-dates a live contract
  (BANKNIFTY January 2025 from the 29th to the 30th; the September 2025 move to
  Tuesdays), which is the same contract and not a roll. Weekly futures, listed
  for FINNIFTY and MIDCPNIFTY, are not the monthly contract.
- **Roll.** A month is wanted while it has more than 3 weekdays to expiry.
  Roll at the close of the latest session, before the next month becomes
  wanted, on which both months traded; on NIFTY and BANKNIFTY that is always
  the last wanted session. Expiry dates are published in advance, so the rule
  is causal.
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
  holdout. Two instruments cannot produce cash-equity trade counts.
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

- **Few independent instruments.** NIFTY and BANKNIFTY are highly
  correlated, so the statistics are weaker than the trade counts suggest. The
  100-trade minimum was kept when the universe shrank, so a slow strategy can
  fail on trade count alone: that means "not enough evidence", not "no edge".
- **End-of-day data only.** Fills at the open and the stop are modelled, and
  no bid/ask history exists.
- **Short positions need margin, not borrowing.** The engine treats a short
  as the mirror of a long. Margin calls and peak-margin rules are not
  modelled (Phase 6).

## Basis and momentum research (protocol v7)

Four more strategies, written and committed on 2026-11-05 **before any of them was
run**. Instruments, roll, execution, costs and gates are those above; the engine is
unchanged.

- **Cash index.** Yahoo's ^NSEI and ^NSEBANK daily closes, stored in the raw store.
  Checked before any run against NSE's underlying column, which its files carry from
  2024-07-05: **identical on all 328 sessions** to 2025-10-31 for both indices. There
  is no such second source before that date. Every futures session from 2019-07-01
  has a cash close.
- **Basis.** (future / cash index − 1) × 365 / days to expiry, on the real contract
  price, so later rolls and a constant shift cannot change it.
- **Sessions with no cash close.** Yahoo has only one of the eight weekend sessions
  in these futures bars (NIFTY on 2025-02-01). A basis rule cannot signal on such a
  day. "The previous n sessions" means the last n that have a cash close, and a month
  starts on its first session with a basis, so BANKNIFTY's February 2025 starts on
  the 3rd. The first code treated any gap as no score, which would have blanked 255
  of 1,327 development sessions on NIFTY and 319 on BANKNIFTY. A coverage check found
  that and it was fixed before any run. A position already open still exits by its
  stop or at the next rebalance.

| id | idea | rules (base) | source |
| --- | --- | --- | --- |
| fut_basis_reversion | basis returns to its norm | z-score of the basis against the previous 63 sessions; long at z ≤ −1.5, short at z ≥ +1.5; out when z crosses 0 or after 10 sessions; stop 2.5 × ATR(14) | MacKinlay and Ramaswamy (1988); the directional use is this project's |
| fut_basis_carry | carry against its own norm | first session of each month: long if the basis is below its previous 126-session median, short if above; held to the next rebalance; stop 3 × ATR(20) | Koijen, Moskowitz, Pedersen, Vrugt (2018), through time on one instrument |
| fut_weekly_momentum | one-month momentum | first session of each week: long if higher than 21 sessions ago, short if lower; held to the next rebalance; stop 3 × ATR(20) | Moskowitz, Ooi, Pedersen (2012); the weekly form is this project's |
| fut_vol_breakout | volatility breakout, daily proxy | close beyond the previous close by 1.0 × the previous day's ATR(14); held 5 sessions; stop 1.5 × ATR(14) | Crabel (1990) |

**Grids** (3 × 3 around the base, pre-registered):

| strategy | parameter 1 | parameter 2 |
| --- | --- | --- |
| fut_basis_reversion | lookback 42 / **63** / 126 | z_entry 1.0 / **1.5** / 2.0 |
| fut_basis_carry | lookback 63 / **126** / 252 | atr_stop 2 / **3** / 4 |
| fut_weekly_momentum | lookback 10 / **21** / 42 | atr_stop 2 / **3** / 4 |
| fut_vol_breakout | k 0.75 / **1.0** / 1.25 | max_bars 3 / **5** / 10 |

### Stated before seeing any result

- **These rules were not written blind.** fut_tsmom and fut_donchian had already
  failed. fut_weekly_momentum is a faster form of an idea known to have failed here.
- **Basis signals carry a market bet.** Convergence is worth a few points, and a
  position's result is mostly the index's move over the holding period. A pass would
  not show that the basis is what made the money.
- **The basis includes dividends and interest.** Neither is taken out, so a large
  dividend in the index looks like a cheap future. Comparing with the recent past
  reduces this but does not remove it.
- **The basis is noisy near expiry.** Rolling 3 weekdays before expiry limits this,
  but dividing by few days still magnifies small differences.
- **The intraday list stays NOT TESTABLE.** Index Futures ORB, VWAP trend following,
  intraday momentum and the intraday form of volatility breakout need bars that no
  free source has. fut_vol_breakout says nothing about them.
