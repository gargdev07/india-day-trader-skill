# Indian market microstructure (NSE)

Research for INDIA QUANT. **Last verified: 2026-11-01.** Every rule lists
its source, how it was verified, its effective date and what it means for
the code. "Primary" means read in the official document itself; "secondary"
means reported by brokers or press and still to be confirmed against the
primary text before it is relied on in live use. Rules expected to change
live in configuration (`config/`), never in code.

## 1. Sessions and calendar

| rule | value | source | verified | effective | implication |
| --- | --- | --- | --- | --- | --- |
| Cash normal market | 9:15 to 15:30 IST, Mon to Fri | NSE market timings | secondary (consistent everywhere; matches Yahoo bar timestamps: 75 five-minute bars 09:15-15:25 on every 2026 session tested) | long-standing | session config; bars outside are dropped |
| Pre-open call auction | 9:00 to 9:08 order entry (random close 9:07-9:08), matching to 9:12, buffer to 9:15 | NSE | secondary | long-standing | the 9:15 bar's open is the auction price; next-open fills should model it |
| F&O normal market | 9:15 to 15:30 IST | NSE | secondary | long-standing | same session object, segment-tagged |
| Trading holidays 2026 | 16 weekday holidays incl. Jan 15 (election) | [NSE/FAOP/71777](https://nsearchives.nseindia.com/content/circulars/FAOP71777.pdf), [NSE/CMTR/72260](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf) | **primary** (both PDFs read) | 2026 | `config/calendar/nse_2026.json`; 2027 must be added from NSE's next circular |
| Muhurat trading | Sunday 2026-11-08, timings by separate circular | FAOP/71777 | primary | 2026-11-08 | special session, not modelled; tools treat the day as closed |
| Intraday square-off (Zerodha MIS) | broker squares off from about 15:20-15:25 | Zerodha support | secondary | broker policy | flat-by 15:15 default |

## 2. Instruments and contracts

| rule | value | source | verified | effective | implication |
| --- | --- | --- | --- | --- | --- |
| Equity series for day trading | EQ allows intraday; BE/BZ are trade-for-trade (delivery only) | NSE `EQUITY_L.csv` series column | primary data | ongoing | universe filter |
| Tick size, cash | by price band: <₹250 ₹0.01; 250-1,000 ₹0.05; 1,000-5,000 ₹0.10; 5,000-10,000 ₹0.50; 10,000-20,000 ₹1; >20,000 ₹5; reviewed monthly | NSE (Zerodha bulletin, Marketcalls) | secondary | 2025-04-15 | must be data per instrument (instrument master), not a band table, once a master exists |
| Index derivatives lot sizes | NIFTY 65, BANKNIFTY 30, FINNIFTY 60, MIDCPNIFTY 120 (Nov-26 contracts) | [NSE `fo_mktlots.csv`](https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv) | **primary data**, downloaded 2026-11-01 | per contract | read from NSE's file per contract; never hard-code. Also present per row in the F&O bhavcopy (`NewBrdLotQty`) |
| Contract value | index derivatives ₹15-20 lakh at introduction; lot sizes reviewed about every 6 months | SEBI circular of 2024-10-01 (F&O measures), NSE implementation | secondary | 2024-11-20 | lot size is time-varying: backtests must use the lot of the contract traded |
| Weekly index expiry | one weekly benchmark per exchange; NSE expiries on **Tuesday** (from Sep 2025); if a holiday, the previous trading day | SEBI circular of 2025-05-26; NSE | secondary; **consistent with primary data**: the 2026-10-30 bhavcopy shows NIFTY expiries 11-03 (Tue), 11-09 (Mon, as 11-10 is a holiday), 11-17 (Tue), 11-23 (Mon, as 11-24 is a holiday), 12-01, 12-29 | 2025-09-01 | expiries read from data (bhavcopy `XpryDt`), never computed from a weekday rule |
| Monthly expiry | last Tuesday of the month (NSE) | secondary | 2025-09-01 | as above |
| F&O ban | a stock enters ban at 95 % of MWPL, exits below 80 %; in ban only position-reducing trades; OI now measured on a futures-equivalent (delta) basis | SEBI F&O measures, May 2025; Zerodha explainer | secondary; dates differ by source (2025-10-01 vs 2025-12-06) | late 2025 | `fo_secban.csv` (primary data file, downloadable) checked daily before any stock-derivative signal |
| Price bands (cash) | 2/5/10/20 % for non-F&O stocks; F&O stocks have dynamic bands | NSE | secondary | ongoing | circuit-locked bars cannot be filled: fill model must refuse fills at the band |

## 3. Costs (effective-dated; all per side unless stated)

| charge | cash intraday | cash delivery | futures | options | source | verified | effective |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NSE transaction + IPFT | ₹307 / crore | ₹307 / crore | ₹183 / crore | ₹3,553 / crore of premium | [NSE/FA/73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf) | **primary** | 2026-03-01 (before: 297+10, 173+10, 3,503+50 from 2024-10-01: same total) |
| STT | 0.025 % sell | 0.1 % buy and sell | 0.05 % sell (was 0.02 %) | 0.15 % of premium on sell (was 0.10 %); exercise 0.15 % (was 0.125 %) | Finance Act 2026 per [Outlook Money](https://www.outlookmoney.com/amp/story/invest/stt-hike-from-april-1-2026-budget-what-it-means-for-futures-and-options-traders), [HDFC Securities](https://www.hdfcsec.com/hsl.docs//Union%20Budget%202026%20Hikes%20Securities%20Transaction%20Tax%20(STT)%20on%20F&O-202602090856100580091.pdf?t=250620261630273027) | **secondary** (F&O change); cash rates long-standing | F&O: 2026-04-01 |
| Stamp duty (buy side) | 0.003 % | 0.015 % | 0.002 % | 0.003 % | Indian Stamp Act amendment 2020, via [Zerodha charges](https://www.zerodha.com/charges) | secondary | 2020-07-01 |
| SEBI turnover fee | ₹10 / crore | same | same | same (on premium) | Zerodha charges | secondary | long-standing |
| GST | 18 % on brokerage + transaction charges + SEBI fee | | | | Zerodha charges | secondary | long-standing |
| Zerodha brokerage | min(₹20, 0.03 %) per order | ₹0 | min(₹20, 0.03 %) | ₹20 flat per order | Zerodha charges | secondary | broker policy |
| DP charge | none | ₹15.34 per scrip per sell day (incl. GST) | none | none | Zerodha charges | secondary | broker policy |

Implication: a cost schedule is a dated record `{segment, component, rate,
basis, side, effective_from, effective_to, source, verified}`; the engine
picks the record in force on the trade date. A backtest must cost a 2025
trade at 2025 rates and a 2026 trade at 2026 rates.

## 4. Brokers, APIs and regulation

| rule | value | source | verified | implication |
| --- | --- | --- | --- | --- |
| SEBI retail algo framework | API orders need an algo ID from the exchange; brokers register strategies; static IP mapped to API keys; daily API logout; full compliance for all brokers from **2026-04-01** | SEBI circular 2025-02-04 and extension SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/132 (2025-09-30), via [Business Standard](https://www.business-standard.com/markets/news/sebi-extends-retail-algo-trading-framework-rollout-to-2026-125093000956_1.html), [NCDEX extension circular](https://ncdex.com/public/uploads/circulars/Extension%20of%20timeline%20for%20implementation%20of%20SEBI%20Circular%20dated%20February%2004,%202025%20on%20%E2%80%98Safer%20participation%20of%20retail%20investors%20in%20Algorithmic%20trading%E2%80%99_1759244184.pdf) | secondary for the details | a paper-only system places no orders and is outside the order-flow rules, but **any** future live automation would need broker-registered strategies and compliance review. Live trading stays disabled |
| Kite Connect | paid API (third-party reports ₹500/app/month); historical data included since Feb 2025 | [Kite forum](https://kite.trade/forum/discussion/8899/rate-limit-of-kite-connect-historical-data-api-and-lookback), [onetradejournal](https://onetradejournal.com/trading-apis/kite-connect-personal-vs-connect) | secondary | not purchased (directive: no paid services) |
| Kite historical data | **no history for expired options**; only day candles for expired futures; minute data only for live instruments | Kite forum staff answers | secondary | broker data cannot support options backtests: use NSE bhavcopies |
| Kite MCP (hosted) | order tools may be excluded on the hosted server | [github.com/zerodha/kite-mcp-server](https://github.com/zerodha/kite-mcp-server) | primary (README) | irrelevant while live is disabled |

## 5. Data sources found in this research

| source | what | access | verified | use |
| --- | --- | --- | --- | --- |
| NSE F&O UDiFF bhavcopy `content/fo/BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip` | every F&O contract each day: OHLC, close, settlement, OI, change in OI, volume, value, underlying price, expiry, strike, lot size | free, no login, no bot check | **downloaded 2026-11-01**: 33,925 rows for 2026-10-30 | the official EOD source for futures and options research (from 2024-07-08) |
| NSE legacy F&O bhavcopy `content/historical/DERIVATIVES/YYYY/MON/foDDMONYYYYbhav.csv.zip` | the same before July 2024 | free | downloaded (2023-06-01) | multi-year EOD derivatives history |
| NSE CM UDiFF bhavcopy `content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip` | official EOD cash prices, unadjusted | free | downloaded | authoritative EOD cash data; needs corporate-action adjustment |
| NSE `fo_mktlots.csv`, `fo_secban.csv` | current lot sizes; today's ban list | free | downloaded | instrument master inputs |
| NSE index lists `ind_nifty50list.csv` etc. | current constituents only | free | used | point-in-time history is NOT available here: survivorship remains |
| Yahoo Finance chart API | intraday (60 days of 5-min), daily | free, unofficial | used | prototyping only; never authoritative |
| Paid vendors (TrueData, GDFL/Global Datafeeds, Kite Connect) | intraday history, options intraday | paid | not evaluated by purchase | documented as the route to intraday options research |

## 6. What this means for the build

1. Options strategies are **testable on end-of-day data** (real contracts,
   real expiries, real lot sizes, settlement prices, OI) but **NOT TESTABLE
   intraday** with free data. No bid/ask history exists in the bhavcopy: a
   spread must be modelled conservatively and stress-tested.
2. Index-derivative lot sizes, expiries and ban lists change: read them from
   NSE files per date.
3. Costs changed twice in 2026 (NSE charges on Mar 1, F&O STT on Apr 1):
   dated cost schedules are required.
4. Constituent history is the largest unsolved data gap (survivorship).
