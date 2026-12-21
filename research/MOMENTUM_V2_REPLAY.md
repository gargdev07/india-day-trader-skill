# Momentum v2: post-holdout historical replay

From 2026-11-02 through 2026-12-10 (the newest session in qdata), protocol v23, each family's frozen base variant (top 15, equal weight, no regime filter). Generated 2026-12-11T23:56:51 by `python -m india_quant.research.mom2_forward`. The replay start precedes the 18 November 2026 strategy freeze. This is reconstructed evidence. A holding is marked at its last close. Nothing here approves a strategy. Prospective evidence requires recording decisions before execution prices arrive.

| family | status | trades | closed | open | avg net R (open marked) | closed avg net R |
| --- | --- | --- | --- | --- | --- | --- |
| mom2_plain | SUSPENDED | 16 | 2 | 14 | 0.8335 | -0.1453 |
| mom2_high52 | SUSPENDED | 22 | 9 | 13 | 0.5428 | 0.4407 |
| mom2_lowvol | SUSPENDED | 18 | 4 | 14 | 0.7786 | 0.2913 |

## mom2_plain: holdings now (14)

| symbol | since | entry | last close | net R so far | weight |
| --- | --- | --- | --- | --- | --- |
| ACUTAAS | 2026-11-03 | 3893.17 | 4275.72 | 0.9397 | 0.066667 |
| ATHERENERG | 2026-11-03 | 1775.13 | 2034.39 | 1.4195 | 0.066667 |
| CUPID | 2026-11-03 | 345.0 | 469.96 | 3.5801 | 0.066667 |
| KMEW | 2026-11-03 | 644.99 | 706.89 | 0.9206 | 0.066667 |
| LAURUSLABS | 2026-11-03 | 2350.81 | 2739.18 | 1.6118 | 0.066667 |
| MTARTECH | 2026-11-03 | 6611.98 | 7183.84 | 0.8185 | 0.066667 |
| PFOCUS | 2026-12-02 | 237.18 | 231.3 | -0.2853 | 0.066667 |
| RATNAVEER | 2026-11-03 | 382.11 | 474.81 | 2.3858 | 0.066667 |
| RAYMOND | 2026-11-03 | 1136.44 | 1314.21 | 1.5235 | 0.066667 |
| SONACOMS | 2026-12-02 | 939.83 | 973.81 | 0.3226 | 0.066667 |
| SYRMA | 2026-11-03 | 1519.86 | 1635.91 | 0.7237 | 0.066667 |
| TDPOWERSYS | 2026-11-03 | 720.22 | 660.7 | -0.8642 | 0.066667 |
| TFCILTD | 2026-11-03 | 158.21 | 172.52 | 0.8659 | 0.066667 |
| WELCORP | 2026-11-03 | 2370.71 | 2300.21 | -0.3355 | 0.066667 |

## mom2_high52: holdings now (13)

| symbol | since | entry | last close | net R so far | weight |
| --- | --- | --- | --- | --- | --- |
| AUROPHARMA | 2026-11-03 | 1689.51 | 1864.74 | 0.9957 | 0.066667 |
| CUPID | 2026-12-02 | 433.83 | 469.96 | 0.7943 | 0.066667 |
| DIVISLAB | 2026-11-03 | 9967.99 | 12729.18 | 2.7295 | 0.066667 |
| GAIL | 2026-12-02 | 190.69 | 201.32 | 0.5192 | 0.066667 |
| GLAND | 2026-11-03 | 3121.84 | 3367.39 | 0.7471 | 0.066667 |
| GLENMARK | 2026-12-02 | 2905.37 | 2989.1 | 0.248 | 0.066667 |
| HAL | 2026-12-02 | 5423.63 | 5473.36 | 0.0411 | 0.066667 |
| INDHOTEL | 2026-11-03 | 829.25 | 903.58 | 0.8578 | 0.066667 |
| MANKIND | 2026-12-02 | 2749.72 | 2733.18 | -0.1009 | 0.066667 |
| MARICO | 2026-12-02 | 942.98 | 938.22 | -0.0889 | 0.066667 |
| SONACOMS | 2026-11-03 | 909.97 | 973.81 | 0.6617 | 0.066667 |
| TFCILTD | 2026-11-03 | 158.21 | 172.52 | 0.8659 | 0.066667 |
| WOCKPHARMA | 2026-12-02 | 2438.73 | 2375.69 | -0.2962 | 0.066667 |

## mom2_lowvol: holdings now (14)

| symbol | since | entry | last close | net R so far | weight |
| --- | --- | --- | --- | --- | --- |
| ACUTAAS | 2026-12-02 | 4091.23 | 4275.72 | 0.4095 | 0.066667 |
| ATHERENERG | 2026-11-03 | 1775.13 | 2034.39 | 1.4195 | 0.066667 |
| CUPID | 2026-11-03 | 345.0 | 469.96 | 3.5801 | 0.066667 |
| GLAND | 2026-12-02 | 3506.05 | 3367.39 | -0.4392 | 0.066667 |
| KMEW | 2026-11-03 | 644.99 | 706.89 | 0.9206 | 0.066667 |
| LAURUSLABS | 2026-11-03 | 2350.81 | 2739.18 | 1.6118 | 0.066667 |
| LENSKART | 2026-12-02 | 730.22 | 714.34 | -0.2557 | 0.066667 |
| MTARTECH | 2026-11-03 | 6611.98 | 7183.84 | 0.8185 | 0.066667 |
| RATNAVEER | 2026-11-03 | 382.11 | 474.81 | 2.3858 | 0.066667 |
| RAYMOND | 2026-11-03 | 1136.44 | 1314.21 | 1.5235 | 0.066667 |
| SONACOMS | 2026-11-03 | 909.97 | 973.81 | 0.6617 | 0.066667 |
| SYRMA | 2026-11-03 | 1519.86 | 1635.91 | 0.7237 | 0.066667 |
| TFCILTD | 2026-12-02 | 174.92 | 172.52 | -0.1747 | 0.066667 |
| WELCORP | 2026-11-03 | 2370.71 | 2300.21 | -0.3355 | 0.066667 |
