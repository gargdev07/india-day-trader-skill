# Exchange margins from NSE SPAN vs the paper simulator (fix plan B15)

Each night `python -m india_quant.research.span report` prices the F&O tracker's structures (one lot, at the money, nearest expiry) from NSE Clearing's SPAN file: SPAN = worst of 16 scenarios on the summed risk arrays plus the calendar-spread charge; exposure = 2 % of the underlying's notional on each future and short option. "simulator" is the paper broker's estimate (`config/paper/execution.json` margin_pct). Error = simulator minus exchange, as a % of the exchange figure. Not included: the extra 2 % ELM on short options on expiry day, broker buffers.

## 2026-11-23 (spot NIFTY 25349.65, BANKNIFTY 62585.35)

| structure | SPAN | exposure | exchange total | simulator | simulator error |
| --- | --- | --- | --- | --- | --- |
| NIFTY long future | Rs 154,913 | Rs 32,955 | Rs 187,867 | Rs 248,671 | 32.4 % |
| NIFTY naked short put | Rs 136,388 | Rs 32,955 | Rs 169,342 | Rs 345,334 | 103.9 % |
| NIFTY short straddle | Rs 122,723 | Rs 65,909 | Rs 188,632 | Rs 692,010 | 266.9 % |
| NIFTY short strangle | Rs 121,081 | Rs 65,909 | Rs 186,990 | Rs 680,622 | 264.0 % |
| NIFTY bull put spread | Rs 7,576 | Rs 32,955 | Rs 40,530 | Rs 28,788 | -29.0 % |
| NIFTY iron condor | Rs 4,780 | Rs 65,909 | Rs 70,689 | Rs 47,531 | -32.8 % |
| BANKNIFTY long future | Rs 176,521 | Rs 37,551 | Rs 214,072 | Rs 283,155 | 32.3 % |
| BANKNIFTY naked short put | Rs 128,806 | Rs 37,551 | Rs 166,357 | Rs 414,140 | 148.9 % |
| BANKNIFTY short straddle | Rs 106,057 | Rs 75,102 | Rs 181,159 | Rs 836,088 | 361.5 % |
| BANKNIFTY short strangle | Rs 105,777 | Rs 75,102 | Rs 180,879 | Rs 824,647 | 355.9 % |
| BANKNIFTY bull put spread | Rs 6,182 | Rs 37,551 | Rs 43,733 | Rs 50,628 | 15.8 % |
| BANKNIFTY iron condor | Rs 1,514 | Rs 75,102 | Rs 76,616 | Rs 97,623 | 27.4 % |

## 2026-11-20 (spot BANKNIFTY 64635.2, NIFTY 25800.6)

| structure | SPAN | exposure | exchange total | simulator | simulator error |
| --- | --- | --- | --- | --- | --- |
| NIFTY long future | Rs 156,651 | Rs 33,541 | Rs 190,192 | Rs 251,309 | 32.1 % |
| NIFTY naked short put | Rs 146,085 | Rs 33,541 | Rs 179,626 | Rs 343,861 | 91.4 % |
| NIFTY short straddle | Rs 139,419 | Rs 67,082 | Rs 206,501 | Rs 685,935 | 232.2 % |
| NIFTY short strangle | Rs 135,647 | Rs 67,082 | Rs 202,728 | Rs 676,669 | 233.8 % |
| NIFTY bull put spread | Rs 7,981 | Rs 33,541 | Rs 41,522 | Rs 21,453 | -48.3 % |
| NIFTY iron condor | Rs 8,447 | Rs 67,082 | Rs 75,529 | Rs 31,853 | -57.8 % |
| BANKNIFTY long future | Rs 181,126 | Rs 38,781 | Rs 219,908 | Rs 290,505 | 32.1 % |
| BANKNIFTY naked short put | Rs 165,844 | Rs 38,781 | Rs 204,625 | Rs 401,118 | 96.0 % |
| BANKNIFTY short straddle | Rs 154,106 | Rs 77,562 | Rs 231,669 | Rs 800,666 | 245.6 % |
| BANKNIFTY short strangle | Rs 152,023 | Rs 77,562 | Rs 229,585 | Rs 790,451 | 244.3 % |
| BANKNIFTY bull put spread | Rs 7,053 | Rs 38,781 | Rs 45,834 | Rs 25,306 | -44.8 % |
| BANKNIFTY iron condor | Rs 5,327 | Rs 77,562 | Rs 82,890 | Rs 38,829 | -53.2 % |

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
