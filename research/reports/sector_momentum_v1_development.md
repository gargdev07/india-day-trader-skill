# sector_momentum@1: development stage

Experiment E00016, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 266 | yes |
| average net R | > 0.0 | 0.0867 | yes |
| profit factor (net) | >= 1.1 | 1.222 | yes |

```json
{
 "trades": 266,
 "win_rate": 0.4624,
 "avg_r": 0.122,
 "avg_r_net": 0.0867,
 "sum_r_net": 23.07,
 "profit_factor": 1.222,
 "max_drawdown_r": 19.84,
 "net_inr": 22751.58,
 "costs_inr": 8892.95,
 "avg_hold_days": 24.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 25,
   "avg_r_net": 0.405
  },
  "2021": {
   "trades": 59,
   "avg_r_net": 0.2833
  },
  "2022": {
   "trades": 39,
   "avg_r_net": 0.0878
  },
  "2023": {
   "trades": 60,
   "avg_r_net": 0.1407
  },
  "2024": {
   "trades": 61,
   "avg_r_net": -0.1697
  },
  "2025": {
   "trades": 22,
   "avg_r_net": -0.2402
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
