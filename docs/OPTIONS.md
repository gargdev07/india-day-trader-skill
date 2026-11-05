# Index options (Phase 5)

These four strategies and their judging rules were written and committed on
2026-11-05, **before any of them was run**:

- protocol v5, `options` section of `config/research/protocol.json`;
- strategy fingerprints in `research/strategy_lock.json`.

Judging is the same staged process as Phases 3 and 4
(`docs/VALIDATION_PROTOCOL.md`): development 2020-07-01 to 2025-10-31,
validation, and a holdout (2025-11-01 to 2026-10-30) used once per version.

```
python -m india_quant.options extract --root ../qdata       # validated fo days -> processed/optidx.parquet
python -m india_quant.research pipeline --root ../qdata     # adds the options strategies
```

## Scope: what this can and cannot test

- **End-of-day only.** Fills come from the daily open and close of real listed
  contracts.
- **Intraday option research is NOT TESTABLE on free data.** No free source has
  intraday option history. Kite Connect does not keep expired options, and
  vendors charge for it. Nothing here says anything about intraday option
  buying or selling.
- **Defined risk only.** The engine refuses any structure with unlimited loss,
  so naked short options cannot be run. R is always the structure's largest
  possible loss at expiry.

## Data

- **Source.** NSE F&O bhavcopies, OPTIDX, NIFTY and BANKNIFTY, within 45 days
  of expiry and 20 % of the near future. Untraded listings are kept, because
  they show what was listed. FINNIFTY and MIDCPNIFTY stay out, as in Phase 4.
- **Forward.** NSE's underlying column is empty before UDiFF, so the forward
  comes from put-call parity at the day's closes. Measured against the real
  future on the same expiry over 1,321 sessions, the gap has a median of 0.012 %
  on NIFTY and 0.017 % on BANKNIFTY, and a maximum of 0.27 %.
- **Monthly or weekly.** A monthly is the last listed expiry of its calendar
  month, and must fall in the month's last 9 days, so that an early weekly
  cannot pass for the monthly while later weeklies are unlisted.
- **Re-dated expiries.** NSE sometimes moves a live contract's expiry. The chain
  follows the change only from the day it happened, so no signal knows it early.
- **Weekly availability.** BANKNIFTY weeklies end in late 2024 and NIFTY's
  expiry day changes in 2025. These come from the files themselves.

## Execution (india_quant/options/sim.py)

- **Size.** One lot of the structure.
- **Liquidity.** Every leg must have traded at least 100 contracts on the signal
  day. The entry day's volume is not known at its open.
- **Entry.** At the next session's open, every leg. A leg with no open means no
  fill; the next session in the window may try again. Unfilled attempts are
  counted in the record.
- **Slippage.** No bid/ask history exists, so it is a model: the larger of 1 % of
  the premium and 0.10 point, against you, per leg, per fill. Stress is 2 %, and
  4 % is reported. A condor has four legs, entering and leaving, so this matters.
- **Exits.** Rules are checked at the close and exit at the next open. The
  planned exit is at the close of the session with 1 weekday to expiry (5 for
  the straddle), so nothing is held to exercise or expiry settlement.
- **Stale legs.** A leg that did not trade at the planned exit is priced from its
  close and settlement price, whichever is worse for the position, and counted.
- **Costs.** Dated Zerodha/NSE option charges per order, every leg both ways:
  ₹20 brokerage, STT on the sell side, exchange and SEBI fees, stamp duty on the
  buy side, GST.
- **Lot.** NSE's lot from the file where it has one (from 2024-07-05). Before
  that, a lot worth ₹5 lakh of the forward (SEBI's minimum then). The ₹20
  brokerage is a real share of an option's risk, and a smaller lot makes it a
  larger share, so the assumption errs towards higher costs.

## The strategies

Strikes are placed in multiples of the day's at-the-money straddle price, so
distance scales with implied volatility. One structure per instrument at a time,
and one per expiry.

| id | structure | rules (base) | source |
| --- | --- | --- | --- |
| opt_monthly_condor | iron condor, monthly | first session with 15–20 weekdays to expiry; sell ± 1.0 × straddle, buy ± 1.5 ×; take profit at half the credit; stop at 2 × credit | Coval and Shumway (2001); Carr and Wu (2009) |
| opt_weekly_condor | iron condor, nearest expiry | first session with 3–5 weekdays to expiry; same strikes; held to 1 weekday before expiry; the wings are the stop | as above; Andersen, Fusari and Todorov (2017) |
| opt_bull_put_spread | put credit spread, monthly | as the monthly condor, puts only, and only with the future above its 200-day average | Whaley (2002); Bondarenko (2014) |
| opt_straddle_low_iv | long straddle, monthly | 15–20 weekdays to expiry, when implied (Brenner–Subrahmanyam approximation) is under 1.0 × 20-session realised; out at 5 weekdays to expiry | Goyal and Saretto (2009), applied through time |

## Gates

They are the futures gates:

- at least 100 trades in development and 15 in the holdout;
- average net R > 0 and profit factor ≥ 1.10 in development;
- validation: bootstrap, costs × 2, slippage 2 %, walk-forward, 3 of 5 positive
  years, 70 % of the grid positive, PBO ≤ 0.30, NIFTY and BANKNIFTY each
  positive, and positive without the 5 best trades.

**Grids** (3 × 3 around the base, pre-registered):

| strategy | parameter 1 | parameter 2 |
| --- | --- | --- |
| the three credit structures | short_mult 0.75 / **1.0** / 1.25 | wing_mult **1.5** / 1.75 / 2.0 |
| opt_straddle_low_iv | ratio_below 0.9 / **1.0** / 1.1 | rv_n 10 / **20** / 40 |

## Known limits, stated before seeing any result

- **No crash in the development period.** It starts 2020-07-01, after the March
  2020 crash, because costs are unsourced before that. Selling volatility looks
  best when no crash is in the sample. A positive result here must be read with
  that in mind. The wings cap the loss on a trade, not the run of losses.
- **Opens are the weakest prices in the file.** An option's first trade of the
  day can be far from fair value, and the slippage model may not cover it.
- **Few independent bets.** NIFTY and BANKNIFTY move together, so monthly trades
  on the two are close to one bet per month.
- **Margin is not modelled.** R is measured on the largest possible loss, which
  is close to, but not the same as, the margin a broker asks for.
- **Tax is not modelled**, as in every phase.
