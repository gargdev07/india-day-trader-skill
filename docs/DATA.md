# Data layer (Phase 1b)

`india_quant/data/`: NSE end-of-day data, downloaded once, kept exactly as
received, validated, and turned into research datasets.

## When to fetch data

The existing research store already contains the multi-year NSE history. Do
not repeat the original date-range ingest as part of starting a paper session.
The ingest command skips dates already present in its raw store and fetches
only missing dates inside the range you request. The nightly daily pipeline
processes the most recently published session and refreshes derived datasets.

For a live intraday paper session, Kotak provides current quotes through its
stream. Start `python -m india_quant.intraday live --top 50 --data-root
../qdata`. The saved NSE data is read locally to choose and classify
instruments. Kotak's current scrip master is fetched to map those symbols to
stream tokens. Quotes then arrive from the live feed and the engine simulates
orders. This path does not ingest historical bhavcopies. It records today's
quotes for replay and audit.

Historical NSE files are used for backtests, forward validation, corporate
action adjustments and checking the local universe. They are not a substitute
for the live quote feed. Use the separate `kotak record` command when you
intend to record market data without starting the paper runtime.

```
python -m india_quant.data ingest  --root ../qdata --start 2021-11-01 --end 2026-10-30
python -m india_quant.data build   --root ../qdata --start 2021-11-01 --end 2026-10-30
python -m india_quant.data process --root ../qdata
python -m india_quant.data report  --root ../qdata --start 2021-11-01 --end 2026-10-30
```

When the archive host is unavailable to the fetcher, download the official UDiFF ZIP through NSE's reports page and import it using its original filename.

```powershell
python -m india_quant.data import-udiff --root ../qdata --files PATH_TO_BHAVCOPY.zip
python -m india_quant.live daily --root ../qdata --refresh-from-cache
```

Import checks the NSE filename against the trading date inside the CSV, preserves the original ZIP and builds its daily Parquet. The offline daily run checks both report segments against the exchange calendar, refreshes the derived datasets and advances the watermark. It requires stored reference answers for unresolved split candidates.

The data folder (default `data/`, git-ignored) can live anywhere; keep it
outside the repository. Requires `pyarrow` for the validated and processed
layers (the skills themselves do not).

## Layers

| layer | what | rules |
| --- | --- | --- |
| raw | `raw/nse/{cm,fo}/YYYY-MM-DD.csv.zip` + `.meta.json` | bytes exactly as downloaded; sha256, URL, UTC retrieval time, version. Never overwritten: a changed download becomes `.v2`. A 404 is stored as a `not_published` marker. Reading re-checks the hash |
| validated | `validated/{cm,fo}/YYYY-MM-DD.parquet` | every row, normalised to one schema for both NSE formats, with quality flags and `valid`. File metadata: raw sha256, parser version, source format and URL, flag counts. Rebuilt only when the raw file or parser changes |
| processed | `processed/cash_eq_adjusted.parquet`, `corporate_actions.parquet`, `instruments_cash.parquet`, `fo_contracts.parquet` | valid rows only; EQ series back-adjusted with the factors detected below |
| reports | `reports/completeness.{json,md}`, `quality.json` | per-weekday publication status, anomalies, thin days, flag totals |

## Sources and formats (verified 2026-11-01)

| file | URL | covers |
| --- | --- | --- |
| cash, UDiFF | `content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip` | from 2024-07-08 (also 2024-07-05) |
| F&O, UDiFF | `content/fo/BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip` | from 2024-07-08 (also 2024-07-05) |
| cash, legacy | `content/historical/EQUITIES/YYYY/MON/cmDDMONYYYYbhav.csv.zip` | to 2024-07-05 |
| F&O, legacy | `content/historical/DERIVATIVES/YYYY/MON/foDDMONYYYYbhav.csv.zip` | to 2024-07-05 |

All from `https://nsearchives.nseindia.com/`, free, no login, no bot check.
The fetcher pauses 0.6 s between requests and retries 429 / 5xx / network
errors with back-off. It never requests today or later, and re-checks a
"not published" answer recorded within 3 days of its date (NSE may publish late).

**Parser cross-check.** NSE published 2024-07-05 in both formats. Parsed
side by side: all 2,775 cash rows identical on open, high, low, close,
previous close, volume, value, trades and ISIN (legacy writes "last" 0 where
UDiFF leaves it blank: normalised to blank); all 33,930 F&O contracts
identical on close, settlement, contracts and open interest.

## Known limits (each is disclosed in research reports)

1. **Lot sizes before 2024-07-08 are unavailable.** Legacy F&O files carry
   none. An estimate from value / (contracts x price) is within 2 % for every
   traded future but exact for only 163 of 544 (measured on 2024-07-05), so
   it is not used. Rupee P&L for F&O before 2024-07-08 is not computable yet;
   per-point research is.
2. **Corporate actions: found in NSE data, confirmed by a second source.**
   NSE's bhavcopies do *not* adjust the previous close on split or bonus
   ex-dates (checked: NESTLEIND 1:10 on 2024-01-05 in a legacy file, and
   BAJFINANCE on 2025-06-16 in UDiFF, both report the unadjusted close). So:
   - a **candidate** is a day where the ISIN changed or the close moved by a
     factor under 0.78 or over 1/0.6 from the stock's last close (0.78 since
     process-2: a 0.6 band missed 1:2 and 1:3 bonuses such as OIL on
     2018-03-27), followed
     across series (a stock moving EQ -> BE -> EQ is not an event; an earlier
     version of this rule produced 205 false events in six months from
     exactly that);
   - it is **confirmed** only when Yahoo's split list (unofficial, kept in the
     raw store) shows a split within one day whose factor matches NSE's price
     ratio within 25 % (an ex-date can move a volatile stock 20 % on top of
     the factor); the adjustment uses that factor;
   - an ISIN change with no price jump within 4 days after a confirmed event
     is the same event (NSE moves the stock to its new ISIN a session later);
   - everything else stays **unconfirmed**: never adjusted, flagged
     `suspect_jump` on that day in `cash_eq_adjusted.parquet`, listed in
     `split_candidates_unconfirmed.parquet`. Backtests must not hold a trade
     across a suspect day. With the wider band a real fall of 22 % or more
     that Yahoo does not explain is also suspect, so dropping those trades
     can hide real losses; research validation reports the dropped trades
     and what they would have made. Known gaps: ETF unit splits and some bonuses
     (e.g. INFIBEAM, March 2022) are missing from Yahoo.
   - Dividends are not adjusted: these are price series, not total return.
   - **Weekend sessions.** NSE sometimes trades at weekends (10 sessions from 2016 to
     2026, including the Budget of 2025-02-01). The ingest asks about every day and NSE's
     answer decides. An earlier version asked for weekdays only; see
     `research/DATA_REVISION_RESULTS.md`.
   - **Known gap: no F&O file for 2021-03-30.** Cash published that day, and NSE answers
     404 for F&O in both file formats.
   Full 5 years: 991 candidates; 404 splits/bonuses confirmed and adjusted
   (e.g. NESTLEIND 1:10 2024-01-05, ADANIPOWER 1:5 2025-09-22 on a +20 % ex-date,
   TTKPRESTIG 1:10); 42 follow-on ISIN switches; 401 ISIN changes with a
   continuous price (ETF reorganisations, listings: nothing to adjust); 144
   unconfirmed price jumps, never adjusted, 83 of them on EQ days marked
   `suspect_jump`. Known second-source gap: Yahoo lists only the split half of
   same-day split + bonus actions (BAJFINANCE 2025-06-16, BAJAJFINSV
   2022-09-13), so those stay unconfirmed rather than being adjusted by a guess.
   Same-day Yahoo events are multiplied before matching; the tolerance is 25 %
   because ex-dates of volatile stocks can move by a full price band.
3. **No bid/ask.** Bhavcopies hold OHLC, close and settlement only. Fills must
   be modelled with a spread and stress-tested.
4. **No point-in-time index membership.** Survivorship bias remains for any
   index-based universe.
5. **End-of-day only.** Intraday research still relies on Yahoo (60 days).
6. The F&O contract master covers futures and index options; stock options
   come in Phase 5.
7. **Lot sizes change during a contract's life.** 982 contracts in the master
   show more than one lot size: NSE's lot revisions apply to open contracts.
   Use the lot in force on each date (the validated F&O row), never one lot
   per contract.
8. **Exchange conventions, not errors.** Series T0 (T+0 settlement, from
   2024-03-28) reports the regular market's close, which can sit outside the
   T0 range (217 rows, flagged `t0_close_is_reference`). NSE's futures close
   is not the last trade for thin contracts (710 rows, flagged
   `close_outside_traded_range`). Both are kept as valid. Traded rows with zero
   OHLC (172, thin far-month futures) are errors and excluded.

## Renamed companies (Phase 1c)

NSE's `content/equities/symbolchange.csv` (free, stored in the raw store as
`reference/symbolchange_<date>.csv`) maps old to new symbols with effective
dates. Processing stitches each company's history under its current symbol
(`symbol`), keeping the traded one (`symbol_as_traded`). A change applies only
to rows before its effective date, so a symbol later reused by another company
is not merged. 258 renames stitched (e.g. ZOMATO -> ETERNAL 2025-04-09; LTI ->
LTIM 2022-12-05 -> LTM 2026-02-27). TATAMOTORS -> TMPV (2025-10-24) was a
demerger: the price drop has no split behind it, so it stays an unconfirmed,
suspect jump. After stitching: 3,113 symbols, 415 confirmed splits/bonuses,
134 unconfirmed jumps.

## Phase 1b result (run 2026-11-02)

Full report: `docs/reports/NSE_EOD_2021-11_to_2026-10.md`.

| | |
| --- | --- |
| weekdays, 2021-11-01 to 2026-10-30 | 1,305 |
| cash / F&O files published | 1,234 / 1,234 |
| neither published (holidays per NSE) | 71; the 13 in 2026 match the NSE circular exactly |
| anomalies (one segment without the other, data on a listed holiday, missing trading day) | **0** |
| thin days (under half the median 2,732 cash rows) | 0 |
| raw data | 1.3 GB, 2,610 files + 1,009 Yahoo split lookups |
| adjusted EQ series | 3,346 symbols, 2,454,490 rows |
| F&O contract master | 203,650 futures and index-option contracts; 116,450 before 2024-07-08 without a lot |
| parser cross-check (2024-07-05, both formats) | identical on every compared field |

Reliability fixes made during the run: a file failing after retries is
skipped and retried next run instead of stopping the whole download (a DNS
failure stopped the first attempt at 2026-01-09); today and future dates are
never requested; a "not published" answer within 3 days of its date is
re-checked; quality-rule changes are part of the validated cache key.

# Incremental refresh failure handling

The daily run fetches only unsettled NSE sessions. A DNS failure stops the
current ingestion run immediately, and a failed fetch skips processing. The
next run retries the missing data. A missing exchange calendar cannot be
resolved by treating absent reports as a holiday.

Run `python -m india_quant.live daily --root ../qdata` after NSE publishes
the required reports. Use `--no-fetch` for an existing processed-data check.
Neither command enables live trading.

