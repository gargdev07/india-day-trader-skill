# Amendment 1 to the gap_and_go confirmatory pre-registration (E00335), 19 Nov 2026

Written and committed **before** the confirmatory run, which has not happened: no Sample A or Sample B result exists.
The user decided it on 19 Nov 2026. Its SHA-256 is recorded in `research/experiments.jsonl` as a `preregistration`
record. E00335's file is unchanged; this document is read together with it, and only the two points below change.

## Why

Fix plan B13's check of the Kotak store against NSE's bhavcopy (`research/KOTAK_DATA_QUALITY.md`) found that Kotak
serves past 5-minute candles **adjusted** for splits, bonuses and some other corporate actions, as of the day they were
fetched. E00335 compares them with NSE's **as-traded** previous close (`close_raw`).

On every day before a later split or bonus, the computed gap is therefore off by the split ratio, and the rule can
never fire. That is 43,748 of 172,895 stored stock-days in Sample A (25 %) and 7,999 of 123,473 after 15 Nov 2024. The
check measured only dates and price scales, never a trade or a return.

## The two changes

1. **Previous close, Samples A and B:** qdata's split- and bonus-adjusted close (`close` in
   `processed/cash_eq_adjusted.parquet`), the same scale as Kotak's stored bars. Sample F keeps NSE's as-traded close
   (`close_raw`): its bars are fetched the day after each session, before any later corporate action.
2. **Quarantine:** a stock-day that fails the bhavcopy check (`india_quant.broker.kotak.quality`, applied by
   `history.load_days`) is not used. This covers days where Kotak's adjustment differs from qdata's (demergers, rights
   issues; for example RELIANCE before July 2023). Quarantined days are counted in the result.

Gate 9 (coverage of at least 90 % of stock-months) is measured on the days left after the quarantine.

Nothing else changes: the rule, grid, execution, costs, universe, samples, gates and procedure are E00335's.
