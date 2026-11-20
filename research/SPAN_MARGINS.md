# Exchange margins from NSE SPAN vs the paper simulator (fix plan B15)

Each night `python -m india_quant.research.span report` prices the F&O tracker's structures (one lot, at the money, nearest expiry) from NSE Clearing's SPAN file: SPAN = worst of 16 scenarios on the summed risk arrays plus the calendar-spread charge; exposure = 2 % of the underlying's notional on each future and short option. "simulator" is the paper broker's estimate (`config/paper/execution.json` margin_pct). Error = simulator minus exchange, as a % of the exchange figure. Not included: the extra 2 % ELM on short options on expiry day, broker buffers.

## 2026-11-19 (spot BANKNIFTY 63063.0, NIFTY 25514.3)

| structure | SPAN | exposure | exchange total | simulator | simulator error |
| --- | --- | --- | --- | --- | --- |
| NIFTY long future | Rs 154,940 | Rs 33,169 | Rs 188,109 | Rs 248,947 | 32.3 % |
| NIFTY naked short put | Rs 142,308 | Rs 33,169 | Rs 175,476 | Rs 339,561 | 93.5 % |
| NIFTY short straddle | Rs 135,362 | Rs 66,337 | Rs 201,700 | Rs 680,990 | 237.6 % |
| NIFTY short strangle | Rs 132,454 | Rs 66,337 | Rs 198,792 | Rs 671,117 | 237.6 % |
| NIFTY bull put spread | Rs 8,002 | Rs 33,169 | Rs 41,170 | Rs 20,875 | -49.3 % |
| NIFTY iron condor | Rs 7,452 | Rs 66,337 | Rs 73,789 | Rs 33,745 | -54.3 % |
| BANKNIFTY long future | Rs 176,752 | Rs 37,838 | Rs 214,590 | Rs 283,858 | 32.3 % |
| BANKNIFTY naked short put | Rs 160,761 | Rs 37,838 | Rs 198,598 | Rs 390,524 | 96.6 % |
| BANKNIFTY short straddle | Rs 149,374 | Rs 75,676 | Rs 225,050 | Rs 780,288 | 246.7 % |
| BANKNIFTY short strangle | Rs 147,583 | Rs 75,676 | Rs 223,258 | Rs 770,388 | 245.1 % |
| BANKNIFTY bull put spread | Rs 6,717 | Rs 37,838 | Rs 44,555 | Rs 24,146 | -45.8 % |
| BANKNIFTY iron condor | Rs 5,057 | Rs 75,676 | Rs 80,732 | Rs 37,632 | -53.4 % |
