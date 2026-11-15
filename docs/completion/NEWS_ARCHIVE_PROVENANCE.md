# Historical news archive: provenance

**Source.** GDELT 1.0 daily Global Knowledge Graph files (`https://data.gdeltproject.org/gkg/YYYYMMDD.gkg.csv.zip`).

**Licence.** GDELT data are free for any use with attribution (The GDELT Project).

**Built by.** `python -m india_quant.news.history_gdelt`, which streams each day file, keeps only the matching records, and discards the download. Each day's source-file sha256 is recorded in `manifest.json`.

## What a record is

A record is one article that meets all four conditions:

* GDELT processed it on day D (UTC).
* It places itself in India: a GKG location with country code IN.
* It comes from an Indian outlet: an `.in` domain or a fixed list of Indian outlets.
* It names an NSE-listed company. Matching is on the exact normalised company name, using the same resolver as the live news engine; single words need 6 or more letters.

Each record keeps the article URL, the source domain, GDELT's day, the organisation and theme lists, the tone, and the theme groups.

GKG 1.0 carries no headline. None is invented, and the URL is the article's identifier.

## Availability (no look-ahead)

GDELT publishes day D's file on the morning of D+1, US time, which is the afternoon of D+1 in India. A record dated D is therefore usable from D+2. A signal at the close of S enters at the open of S+1, so it may use records dated S-1 and earlier only.

## Coverage

Days ok: 1959 of 1979 attempted (2020-06-01 to 2025-10-31). Records: 380754.

Combined fingerprint of the source files: `428f2ac0123af178a76ab9d2eeb6c26e3928d39e6d2d175c28f2cd2c3d9d8fb5`.

| year | records |
| --- | --- |
| 2020 | 39848 |
| 2021 | 55045 |
| 2022 | 49291 |
| 2023 | 78332 |
| 2024 | 91087 |
| 2025 | 67151 |

| theme group | records |
| --- | --- |
| other | 164494 |
| market_commentary | 120760 |
| management | 71073 |
| monetary_policy | 42987 |
| deals | 39931 |
| legal_regulatory | 31602 |
| earnings | 863 |

Most-covered companies: RELIANCE 41560, INFY 41002, TMCV 32392, AXISBANK 27449, TATASTEEL 25587, INDUSINDBK 20604, TCS 17377, KOTAKBANK 17311, ADANIENT 13913, BAJAJ-AUTO 13471, PNB 12640, IOC 11872, HYUNDAI 10638, PFIZER 10355, CANBK 9765, BPCL 9174, EICHERMOT 8289, HAL 8246, GEOJITFSL 7660, BEL 7220.
Main sources: indiatimes.com 89031, business-standard.com 38725, thehindubusinessline.com 25818, moneycontrol.com 25182, businesstoday.in 18069, livemint.com 16072, financialexpress.com 15484, thehindu.com 15025, aninews.in 11004, freepressjournal.in 9004, webindia123.com 8483, india.com 8052, ndtv.com 7758, hindustantimes.com 5881, telegraphindia.com 5411.

## Known limits

* **Names are today's.** Entity names come from NSE's current list. A company renamed or delisted since may be missed, and the matching misses many mentions rather than guess.
* **Theme labels are GDELT's.** They come from GDELT's machine-coded themes, not from exchange filings: "earnings" is news about results, not the filing itself.
* **No RBI or SEBI events.** GDELT's organisation names for RBI and SEBI were not matched reliably, so the archive has no market-scope regulator events. Index strategies therefore get no news-aware run.
* **Exchange and regulator archives are not used.** NSE and BSE announcements are behind internal website APIs. RBI and SEBI refused automated requests: RBI blocks non-browser clients even for robots.txt, and SEBI's firewall returned "Unauthorized Activity". Licensed alternatives are listed in `NEWS_ARCHIVE_OPTIONS` below.

## NEWS_ARCHIVE_OPTIONS (licensed, not bought: they need your approval)

| provider | content | history | cost | notes |
| --- | --- | --- | --- | --- |
| NSE Data and Analytics, corporate data | announcements, results, shareholding, corporate actions (with dissemination data) | multi-year | about Rs 10.6 lakh a year (domestic list price seen) | EOD delivery by SFTP after 20:00 IST |
| BSE market data products, historical corporate data | results, shareholding, corporate actions | since 2006 | on request | BSE historical corporate data |
| CMIE Prowess / Capitaline / LSEG / Bloomberg / Factiva / RavenPack | filings, news, analytics | 10+ years | institutional subscriptions | timestamps vary by product |
| GDELT 2.0 GKG (15-minute files) via Google BigQuery | the same feed as here, 15-minute timestamps | 2015 onwards | free tier 1 TB a month, then per TB scanned (needs your Google Cloud account) | would cut the availability lag from about 2 days to under 1 hour |
