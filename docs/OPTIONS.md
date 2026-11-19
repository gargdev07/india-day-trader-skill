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

## Directional and expiry research (protocol v7)

Five more strategies, written and committed on 2026-11-05 **before any of them
was run**. Data, execution, costs and gates are those above; the engine is
unchanged. Debit structures have no stop or profit-take rule: the debit is R, the
largest possible loss.

| id | structure | rules (base) | source |
| --- | --- | --- | --- |
| opt_tsmom_long_option | long call or put, monthly | first session with 15–20 weekdays to expiry: at-the-money call if the future is above its level 252 sessions ago, put if below; out at 5 weekdays to expiry | Moskowitz, Ooi, Pedersen (2012) for the signal; Coval and Shumway (2001) |
| opt_tsmom_debit_spread | bull call or bear put spread, monthly | same timing and signal; buy at the money, sell the option nearest forward ± 1.0 × straddle | as above |
| opt_breakout_long_weekly | long call or put, nearest expiry | 3–5 weekdays to expiry and a close beyond the previous 20 sessions' highest or lowest close; out at 1 weekday to expiry | Donchian's channel, in Faith (2007); the option form is this project's |
| opt_expiry_day_condor | iron condor, expiry day | strikes chosen at the close 1 weekday before expiry (± 1.0 and ± 1.5 × straddle); in at the expiry session's open, out at its close | Andersen, Fusari, Todorov (2017); Coval and Shumway (2001) |
| opt_expiry_straddle | long straddle, expiry day | at the money, same timing as the condor | the opposite side of the condor |

**Grids** (3 × 3 around the base, pre-registered):

| strategy | parameter 1 | parameter 2 |
| --- | --- | --- |
| opt_tsmom_long_option | lookback 63 / 126 / **252** | exit_left 1 / **5** / 10 |
| opt_tsmom_debit_spread | lookback 63 / 126 / **252** | short_mult 0.5 / **1.0** / 1.5 |
| opt_breakout_long_weekly | channel 10 / **20** / 40 | entry_left 4 / **5** / 6 |
| opt_expiry_day_condor | short_mult 0.75 / **1.0** / 1.25 | wing_mult **1.5** / 1.75 / 2.0 |
| opt_expiry_straddle | entry_left **1** / 2 / 3 | otm_mult **0** / 0.25 / 0.5 |

### Stated before seeing any result

- **These rules were not written blind.** Phases 3 to 5 had already been read. The
  year's direction and the channel rule both failed on futures in Phase 4, and the
  weekly condor lost in Phase 5. The new strategies ask whether the option form
  changes that, but their author knew those outcomes.
- **Two opposite trades are tested.** The expiry-day condor and straddle take
  opposite sides of nearly the same options. If one looks good, that alone is weak
  evidence, because one side of a coin-flip usually does. With 30 daily strategies
  now judged by these gates, some passes by chance are to be expected.
- **Expiry-day fills are the weakest in this research.** Both ends of the trade are
  on one day: an opening print and a closing price. Near expiry the slippage floor
  of 0.10 point can be a large share of a cheap wing, and last-minute spreads may be
  worse than modelled.
- **Expiry-day strikes are chosen on the eve.** Nothing is known of the expiry
  session before its open, so strikes can be far from where it opens.
- **The close is not settlement.** The exit is at the session's close, as a trade in
  the market, so settlement charges are not modelled.
- **Weekend sessions and expiry.** "1 weekday to expiry" counts weekdays, so a
  weekend session between the eve and expiry would enter a session early. Checked
  before any run: in the development data the session after every expiry eve is the
  expiry itself, on both indices.
- **BANKNIFTY's weeklies end in late 2024**, so its expiry-day and weekly-breakout
  trades get much rarer after that.
- **Monthly trades are few.** Two monthly strategies on two indices can only just
  reach 100 trades, and a 252-session look-back reduces that. A shortfall means
  rejected on the trade minimum, as in earlier phases.
