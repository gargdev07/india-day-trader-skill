# Pre-registered candidates for the go-live test

Written and committed on 2026-11-01, BEFORE any of these was backtested. Each
candidate is run once, with exactly these settings, through the unchanged
go-live test (`backtest.py validate`). No setting is changed after seeing a
result. If none passes, the answer is "none passes".

Why: trying many variants on the same data always finds one that looks good
by luck. A rule chosen in advance, from published research, and judged on
two groups of stocks and the latest 12 months, is much harder to fool.

## Common to all

- Data: Yahoo daily bars, 5 years to 2026-10-30, Nifty 50 and Nifty Next 50
  (today's lists; survivorship flatters every long), plus the Nifty 50 index
  (`^NSEI`) for the market filter.
- Long only, delivery (CNC): no brokerage, STT 0.1 % each side, stamp 0.015 %
  on the buy, NSE 0.00297 %, SEBI ₹10/crore, GST 18 %, DP ₹15.34 per sell.
  Slippage 3 bps a fill. Entries at the next session's open after a signal.
- Every trade has a protective stop (the pack's rule), counted as 1R.
  Sized like the pack: ₹1,000 max loss, 75 % position cap on ₹1,00,000.
- A day that opens through the stop fills at the open; a day that touches
  the stop fills at the stop.
- Market filter: no new entries unless the Nifty 50 index closed above its
  200-day average the day of the signal.

## Candidate 1: `rsi2_trend` (short-term pullback in an uptrend)

Source: Larry Connors and Cesar Alvarez, "Short Term Trading Strategies That
Work" (2008), the RSI(2) pullback.

- Signal: close above its 200-day average, and RSI(2) under 10.
- Exit: the first close above the 5-day average, sold at the next open; or
  the close of the 10th session; stop 2.5 x ATR(14) under the entry.
- Baseline: the same exits from every stock and day above its 200-day average.

## Candidate 2: `momentum_12_1` (cross-sectional momentum, monthly)

Source: Jegadeesh and Titman (1993); in India, the NSE Nifty200 Momentum 30
index methodology and studies of Indian momentum (e.g. Sehgal and Balakrishnan).

- On the first session of each month: rank stocks with 252+ sessions by their
  return from 252 to 21 sessions ago. Take the top 10 that also close above
  their 200-day average.
- Hold until the first session of the next month (sold at its open), or the
  stop: 3 x ATR(14) under the entry.
- Baseline: every stock above its 200-day average at each rebalance, same holding.

## Candidate 3: `high52_trend` (52-week-high trend following)

Source: George and Hwang, "The 52-Week High and Momentum Investing" (2004).

- Signal: a close at or above the highest close of the previous 251 sessions.
- Exit: the first close below the 20-day average, sold at the next open; or
  the close of the 40th session; stop 3 x ATR(14) under the entry.
- Baseline: the same exits from every stock and day above its 200-day average.

## The test (unchanged)

PASS only if all hold: at least 300 trades; average R after costs above 0 on
the Nifty 50 AND on the Nifty Next 50; better than its baseline on each; the
lower end of the 90 % resampled range of the combined average above 0; the
last 12 months above 0.
