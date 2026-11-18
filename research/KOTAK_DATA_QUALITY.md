# Kotak history against NSE's bhavcopy (fix plan B13), first full check, 18 Nov 2026

`python -m india_quant.broker.kotak quality --data-root ../qdata --from 2021-11-01 --date 2026-11-17`, over every
stock in `../market_history/kotak/5min` (259 stocks). Rules: `india_quant/broker/kotak/quality.py`. Report:
`../market_history/kotak/quality/2026-11-18.json`. Quarantine: `../market_history/kotak/quarantine.json`, which
`history.load_days` applies, so research never sees those days.

| stock-days | passed | quarantined | truncated (reported only) | no bhavcopy yet |
| --- | --- | --- | --- | --- |
| 290,325 | 271,856 | **14,342 (4.9 %)** | 11,866 | 4,127 |

Failed checks: range 12,613; candles 1,385; volume 604.

## What was found

1. **Kotak adjusts past prices, not past volumes.** On 50,201 stock-days that qdata split- or bonus-adjusted, Kotak's
   prices matched the adjusted series on 42,819 and its volume matched the as-traded volume on 49,239. Example:
   ADANIPOWER's 1:5 split of 22 Sep 2025, whose 19 Sep candles sit at about Rs 135, not the Rs 676 it traded at.
2. **Kotak also adjusts for events that qdata does not**, such as demergers and rights issues. Almost all range failures
   are 26 stocks whose whole history before such an event is on a different price scale. The largest:
   - ADANIENT 983 days;
   - INOXWIND 897;
   - BAJFINANCE 878;
   - M&MFIN 855;
   - BPCL and HINDPETRO 636 each;
   - BDL 616;
   - RELIANCE 413, before the Jio Financial demerger of July 2023, about 9 % apart.

   These days are quarantined. They are not wrong in themselves, but they cannot be put next to an NSE close.
3. **Since August 2026, Kotak serves each day only to the 15:10 candle.** 15:15–15:25 are missing, while every earlier
   month runs to 15:25. Intraday strategies exit at the 15:10 candle's open, so the days stay usable. They are flagged
   "truncated", and their volume is not judged.
4. **Volume rule (a deviation from the plan's 2 % both ways).** Kotak's total may be at most 2 % above NSE's and at most
   10 % below it. NSE's daily volume also counts the block-deal windows and the 15:40–16:00 closing session, which have
   no candle. So Kotak is legitimately 2–7 % short on about 7 % of complete days, and never over.
5. **The open is reported, not judged.** NSE's open is the pre-open auction price. Kotak served a 09:10 pre-open candle
   only on older days, so recent 09:15 candles open at the first continuous trade.

## Consequence for B10 (gap_and_go): amended before it runs (E00337, the user's decision of 19 Nov 2026)

The pre-registration measures the gap against NSE's **as-traded** previous close (`close_raw`), but Kotak's bars are
**adjusted**. On every day before a later split or bonus, the computed gap is off by the split ratio, so the rule can
never fire. That is 43,748 of Sample A's 172,895 stored stock-days (25 %), and 7,999 of 123,473 (6.5 %) after 15 Nov
2024.

`india_quant.intraday.research.previous_closes_by_date(..., column="close")` gives the adjusted close, on the same
scale as Kotak's bars. The quarantine keeps out the days where even that does not line up. Amendment 1
(`research/PREREGISTRATION_GAP_AND_GO_AMENDMENT_1.md`, recorded as E00337) applies both to Samples A and B;
`research/gap_and_go_confirm.py` checks both documents' hashes before it runs.

## Not done yet

- **A month of nightly runs:** `python -m india_quant.broker.kotak nightly` asks for the access token, so it runs in
  the user's terminal. Running it unattended needs a token source the user chooses.
- **`history-probe` of the true look-back limit:** needs the token.
