# Gap research results (2026-11-05)

These results come from protocol v7 (`docs/OPTIONS.md`, `docs/FUTURES.md`). The rules
were committed before any of these runs (commits `365fab9` and `dd3f75c`).

- **Data:** NSE F&O bhavcopies including the weekend sessions added by the data
  revision (`research/DATA_REVISION_RESULTS.md`); cash index closes for the basis.
- **Development period:** 2020-07-01 to 2025-10-31.
- **Records:** experiments E00057 to E00067 in `research/experiments.jsonl` (hash chain
  intact, every record from a clean commit); per-stage reports in `research/reports/`.

## Outcome

**No strategy passed validation, so no holdout was used.** All nine are REJECTED, each
by a check written down before it ran. Across Phases 3 to 5 and this research, **none of
the 30 testable daily strategies qualifies for paper trading.**

| strategy | trades | win rate | avg net R | profit factor | Sharpe | stage reached | why it was rejected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fut_basis_reversion | 177 | 58 % | +0.081 | 1.36 | 0.63 | validation | PBO 0.73 (limit 0.30); bootstrap lower bound −0.009 |
| fut_vol_breakout | 259 | 51 % | +0.082 | 1.21 | 0.48 | validation | Bootstrap lower bound −0.037; 44 % of the grid positive (minimum 70 %) |
| fut_weekly_momentum | 554 | 49 % | +0.007 | 1.03 | 0.11 | development | Profit factor under 1.10 |
| fut_basis_carry | 128 | 41 % | −0.178 | 0.65 | −0.86 | development | Loses after costs |
| opt_expiry_day_condor | 476 | 67 % | −0.036 | 0.84 | −0.40 | development | Loses after costs (see the caveat below) |
| opt_expiry_straddle | 492 | 33 % | −0.138 | 0.61 | −1.51 | development | Loses after costs |
| opt_breakout_long_weekly | 263 | 32 % | −0.188 | 0.62 | −1.23 | development | Loses after costs |
| opt_tsmom_long_option | 128 | 27 % | −0.261 | 0.55 | −1.21 | development | Loses after costs |
| opt_tsmom_debit_spread | 128 | 29 % | −0.265 | 0.52 | −1.34 | development | Loses after costs |

R is the points risked to the stop for futures, and the structure's largest possible
loss for options. The full metric list for all 30 strategies, with monthly performance,
is in `research/METRICS.md`.

## One caveat on a rejection

**opt_expiry_day_condor's rejection depends heavily on a cost assumption.** Before
charges it makes +0.084 R a trade. Charges take 0.12 R, nearly all of it the flat ₹20
brokerage on eight orders, about ₹193 a trade.

Before 2024-07-05 the files carry no lot size, so a lot worth ₹5 lakh is assumed: 21 to
33 units on NIFTY in these trades, far smaller than the 75 and 50 unit lots recalled for
those years, which were not checked here. A small lot makes flat brokerage a larger
share of the risk. This was stated in advance as erring towards higher costs. Measured
from the saved trades, by changing costs only:

| costs | avg net R | profit factor | development gate |
| --- | --- | --- | --- |
| × 1 (as recorded) | −0.036 | 0.84 | fail |
| × 0.5 | +0.024 | 1.11 | would pass, narrowly |
| × 0.25 | +0.054 | 1.27 | would pass |

**The verdict stays REJECTED**, because the rule was fixed before the run. These
sensitivity rows are arithmetic, not experiments, and they prove little:

- From 2024-07-05, where the lots are real, net R is −0.0004 over 91 trades: about zero,
  not positive.
- Three trades with a very small risk (under 25 % of the spread's width) average +3.45 R
  gross. The other 473 average +0.063 R. A morning gap through the strikes can make R
  tiny, which inflates these ratios.
- It would still have had to pass validation, and the expiry-day fills are the weakest
  prices in this research.
- This reading was found after seeing the result, so it is a question for a new
  pre-registered version with real lot sizes, not evidence of an edge.

## What the results say

### Directional options lost, mostly to premium

Buying options in the year's direction lost about a quarter of the premium a trade.
Puts did by far the worst (−0.65 R on 35 long puts, −0.63 R on 35 bear put spreads), in
a period when the NIFTY future rose from about 10,400 to about 25,900. Calls were on the
right side of that rise and still lost (−0.11 R on 93 long calls, −0.13 R on 93 bull
call spreads).

The debit spread did not improve on the long option: −0.265 R against −0.261 R. One
likely reason, not measured separately, is that the sold leg lowers the debit but caps
the gains, and R shrinks with the debit. The weekly breakout calls were closer (−0.03 R on 168) and its
puts far worse (−0.46 R on 95).

### Expiry day: sellers ahead before charges, buyers behind

The two opposite trades agree. The long straddle loses before charges (−0.114 R) and
after them (−0.138 R). The condor gains before charges and loses after. Weekly expiries
(+0.110 R gross) did better than monthly ones (0.000 R gross) for the condor; that split
was not a test, and it was looked at only after the result.

Long options lost on all these rules, which fits the short-volatility premium that
Phase 5 could not establish. That is a weak reading: Phase 5's weekly and monthly
condors lost even before charges.

### fut_basis_reversion came closest, and is still rejected

It passed seven of nine validation checks: doubled costs (+0.067 R), 5 bps slippage
(+0.047 R), walk-forward (+0.062 R), 4 of 5 positive years, all 9 grid variants
positive, both indices (NIFTY +0.029 R, BANKNIFTY +0.137 R), and without its 5 best
trades (+0.043 R).

It failed the bootstrap narrowly (−0.009 R) and PBO clearly (0.73). **Neither limit is
being moved.** As with opt_bull_put_spread, all nine variants are positive and PBO is
high, so the check speaks to choosing between variants more than to whether any effect
exists. It also weighs against this strategy that:

- slippage of 10 bps, reported only, takes it to −0.007 R;
- most of it comes from BANKNIFTY and from 2024 and 2025 (2023 is −0.124 R);
- it is the closest of nine new strategies, tried among 30, and something this close can
  appear by chance after that many tries.

Unlike the other long-short rules here, its short side also made money (+0.050 R on 109)
in a rising market, with the long side ahead (+0.130 R on 68). So it is not simply a bet
on the market rising. That does not show the basis caused the gains: a position's result
is still mostly the index's move while it is held.

### fut_vol_breakout depends on its exact settings

It reached validation with +0.082 R, but only 4 of 9 grid variants are positive: changing
the 5-session hold to 3 or 10 turns the base rule negative. All of its gain is on the long
side (+0.216 R long, −0.044 R short), which is what a rising market would produce. Its
worst trade, −2.67 R, is a short stopped out by the gap on 2024-06-03.

This is a daily proxy. It says nothing about the intraday form, which stays NOT TESTABLE.

### Momentum and carry

fut_weekly_momentum is close to flat. Its R and rupee results disagree: +3.9 R in total
but −₹63,887, because later lots are larger and fell in a weaker period. fut_basis_carry
loses on both sides, and more on BANKNIFTY than NIFTY.

## Audit

- **By hand.** A long option, a debit spread and a basis signal were recomputed from raw
  quotes and match the records: for example the BANKNIFTY March 2023 spread (entry 453.00,
  exit 107.13, −0.7635 R), and a BANKNIFTY basis of 14.32 % against a mean of 7.95 % and
  standard deviation of 2.58 %, which is z = +2.47.
- **Stale exits.** One long-option trade recomputed differently, and the rule explains it:
  the leg did not trade at the exit, so it was priced at the worse of close and settlement
  as documented (0.05, not a stale close of 10.10). Two legs on the long option and one on
  the spread were stale; the other strategies had none.
- **Losses past 1 R on the condor.** 49 of 476 trades lost more than 1 R before charges,
  worst −2.58 R on 2022-02-24, the day Russia invaded Ukraine. BANKNIFTY gapped through
  the put strikes at the open, so the credit nearly equalled the width and the risk was
  only about 46 points. The closing prints then sat wider than the 300-point spread. R is
  the largest loss at expiry, and an exit in the market at slipped closing prices can
  exceed it.
- **Closing prints against settlement.** Valuing the same exits at intrinsic value on the
  cash close moves the condor from +0.084 R to +0.097 R gross, and the straddle from
  −0.114 R to −0.090 R. The closes are slightly worse than settlement, and the conclusions
  do not change.
- **Cash index.** Yahoo's closes match NSE's underlying column on all 328 sessions where
  the file has one.
- **Fills.** Unfilled attempts: condor 5, debit spread 9, long option 6, breakout 1,
  straddle 0. The condor has 16 fewer trades than the straddle, because it needs four
  traded legs.

**A bug found before the runs:** a coverage check showed the first basis code would have
blanked 255 and 319 development sessions, because Yahoo lacks most weekend sessions. It
was fixed and committed before any run (`dd3f75c`). It computed no returns.

## Limits

- **The rules were not written blind.** Phases 3 to 5 had been read first, as stated in
  advance.
- **Many tries.** 30 strategies have now been judged on one five-year period, in 93
  recorded variant runs, before counting the data revision. Passes by chance should be
  expected, and few independent bets lie behind these counts: the two indices move
  together.
- **Modelled fills.** No bid/ask history exists, and opens and expiry-day closes are the
  weakest prices in the file.
- **Rising market.** The period has no crash like March 2020, and shorts and puts were up
  against a strong rise. A result on the short side says little about other markets.
- **Missing sessions.** NSE has no F&O file for 2021-03-30. Yahoo has only one weekend
  session, so basis rules cannot signal on the others.
- **Not modelled.** Margin and tax.
- **Metrics count P&L at exit**, so Sharpe and Sortino miss swings inside a holding
  period. They are reported, not judged. High Sharpes on rejected cash strategies in
  `research/METRICS.md` do not overturn those rejections.

## What is still open

Section 5b of `docs/ARCHITECTURE_AND_ROADMAP.md` lists it: the intraday futures and option
research (no free data), stock futures and stock options, ML research and regime analysis.
