# fut_donchian@1: development stage

Experiment E00021, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 67 | **no** |
| average net R | > 0.0 | -0.2243 | **no** |
| profit factor (net) | >= 1.1 | 0.651 | **no** |

```json
{
 "trades": 67,
 "win_rate": 0.2985,
 "avg_r": -0.2028,
 "avg_r_net": -0.2243,
 "sum_r_net": -15.03,
 "profit_factor": 0.651,
 "max_drawdown_r": 24.07,
 "net_inr": -288166.52,
 "costs_inr": 25199.19,
 "avg_hold_days": 32.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 7,
   "avg_r_net": 0.9929
  },
  "2021": {
   "trades": 11,
   "avg_r_net": -0.1055
  },
  "2022": {
   "trades": 12,
   "avg_r_net": -0.4801
  },
  "2023": {
   "trades": 12,
   "avg_r_net": -0.0306
  },
  "2024": {
   "trades": 16,
   "avg_r_net": -0.8425
  },
  "2025": {
   "trades": 9,
   "avg_r_net": -0.1348
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
