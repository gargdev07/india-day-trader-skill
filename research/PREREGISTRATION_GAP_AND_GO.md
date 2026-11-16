# Pre-registration: gap_and_go@1 confirmatory test (16 Nov 2026)

Written and committed **before** any of the data below is fetched, and before any run on it. Its SHA-256 is recorded
in `research/experiments.jsonl` as a `preregistration` record. Any change after that is a new pre-registration, not an
edit.

## Why

On 16 Nov 2026 gap_and_go@1 was run for the first time on Kotak Neo 5-minute bars: 50 stocks, 15 Nov 2024 – 13 Nov 2026
(`docs/completion/INTRADAY_KOTAK_BACKTEST_2026-11-16.md`). The result:
- 224 trades;
- +0.133 net R per trade, with a 90 % range of +0.035 … +0.227;
- 17 of 25 months positive.

It was the only positive result of the seven intraday strategies, and the other six failed. That makes it a
**selected** result, recorded here as an exploratory trial. The stocks were chosen with knowledge of 13 Nov 2026 (the
most-traded stocks on that date), so it is also exposed to selection bias.

**Already-seen data, which cannot be evidence:**
- 15 Nov 2024 – 13 Nov 2026 for these 50 symbols: AMBER APOLLO AXISBANK BAJFINANCE BFUTILITIE BHARTIARTL BLSPOLY BSE
  CUMMINSIND CUPID DIVISLAB ENRIN ETERNAL GODREJIND GROWW GVT&D HDFCBANK HINDALCO ICICIBANK IDEA IIFLCAPS INDHOTEL
  INDIGO INFY ITI JPL KALYANKJIL KOTAKBANK LAURUSLABS LT M&M MANAPPURAM MARUTI MCX MEESHO MONEYVIEW MSTCLTD NETWEB
  PAGEIND PAYTM PNB POLICYBZR POWERINDIA RELIANCE SBIN SHRIRAMFIN SSRETAIL TCS TDPOWERSYS V2RETAIL;
- the 60 Yahoo sessions to 13 Nov 2026 for the 41 symbols in `../intraday_research/yahoo5m`.

## The rules, frozen

- **Strategy:** gap_and_go@1 exactly as in `india_quant/strategy/library.py`:
  - gap_min_pct 2.0, or_bars 3, target_r 2.0, last_entry "11:00";
  - the session opens at least 2 % above the previous NSE close;
  - the 09:15–09:30 low stays above that close;
  - the first 5-minute close above the 09:15–09:30 high, by 11:00, is the signal;
  - stop at the 09:15–09:30 low, rounded down to the 0.05 tick;
  - target 2R.
- **Previous close:** NSE's official close (`close_raw` in `qdata/processed/cash_eq_adjusted.parquet`).
- **Execution** (`india_quant.intraday.research.simulate_day`, unchanged):
  - entry at the next bar's open plus 3 bps;
  - a bar touching both stop and target counts as the stop;
  - a gap through the stop exits at the open;
  - time exit at the open of the 15:10 bar;
  - NSE `cash_intraday` charges on both orders;
  - Rs 1,000 risk per trade, capped by Rs 1,00,000 capital;
  - one trade per stock per day.
- **Parameter grid for PBO and sensitivity:** 36 variants, base (2.0, 2.0, "11:00"):
  - gap_min_pct 1.5 / 2.0 / 2.5 / 3.0;
  - target_r 1.5 / 2.0 / 3.0;
  - last_entry "10:30" / "11:00" / "12:00".

## Universe: point in time, no hindsight

`liquid100_pit` is protocol v21's liquid-universe rule (`india_quant.research.data.liquid_universe`, fund units
excluded) with size 100:
- on the first session of each month, the 100 EQ stocks with the highest median traded value over the previous 63
  sessions;
- each must have closed at Rs 50 or more and traded in the 5 sessions before;
- computed only from qdata rows before that session;
- membership holds for the calendar month.

A stock's trades count only on days it was a member.

## Samples

| Sample | Period | Stocks | Role |
|---|---|---|---|
| **A (time-unseen)** | The earliest Kotak 5-minute date to 14 Nov 2024 | liquid100_pit members | **Primary**, if Kotak serves at least 12 months before 15 Nov 2024 |
| **B (stock-unseen)** | 15 Nov 2024 – 13 Nov 2026 | liquid100_pit members, **excluding the 50 seen symbols** | Primary if A is unavailable, otherwise secondary |
| **F (forward)** | Sessions from 17 Nov 2026 | liquid100_pit members | The holdout |

Sample F works like this:
- after each session, that day's Kotak 5-minute bars are fetched;
- the frozen rules are run on them;
- the trades are recorded, and no parameter is ever chosen on F.

## Gates

These are applied to the primary sample. Every one must pass. The thresholds are protocol v21's; three checks are
adapted for intraday data and marked *.

1. At least 200 trades. Average net R > 0. Profit factor ≥ 1.1.
2. Block-bootstrap lower 5 % bound > 0 (`stats.block_bootstrap`: calendar months of the exit, 5,000 resamples, seed
   20261102).
3. Stress, with costs × 2 and slippage 10 bps: average net R > 0.
4. \* Calendar half-years: the base rule's average net R is positive in at least 60 % of them. This replaces yearly
   folds, because the sample is too short for 5 yearly walk-forward folds.
5. Both halves of the universe positive: rank 1–50 and rank 51–100 on the signal date.
6. Without the 5 symbols with the largest total net R: average net R > 0.
7. PBO: the median of `stats.pbo_distribution` over the 36 variants is ≤ 0.3.
8. Sensitivity: at least 70 % of the 36 variants have average net R > 0.
9. \* **Coverage:** Kotak has bars for at least 90 % of the universe's stock-months. Below that the result is
   **INCONCLUSIVE**, not PASS or FAIL. Kotak's scrip master lists only current instruments, so stocks that were delisted
   or renamed can be missing; that is a survivorship bias.

If A is primary, B must also have average net R > 0 (gate 10*).

**Holdout (F):** after at least 30 trades, average net R > 0, and > 0 at costs × 1.5 (protocol v21 holdout gates).

## Procedure

1. Commit this file. Record the exploratory run and this pre-registration in `research/experiments.jsonl`.
2. Measure Kotak's depth (`python -m india_quant.broker.kotak history-probe`). Fetch the needed history for every
   liquid100_pit member, outside the repository.
3. Run A and B **once**, from a committed clean tree. Record the results in `research/experiments.jsonl`.
4. **FAIL is final:** no gap_and_go@2 to rescue it. **PASS** makes gap_and_go eligible for the forward holdout F, not
   for approval. Paper approval needs a holdout PASS and the user's decision.
5. Until then, gap_and_go trades only in the intraday shadow book, as it does now.
