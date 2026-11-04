# fut_rsi2@1: development stage

Experiment E00022, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 135 | yes |
| average net R | > 0.0 | -0.0487 | **no** |
| profit factor (net) | >= 1.1 | 0.825 | **no** |

```json
{
 "trades": 135,
 "win_rate": 0.5333,
 "avg_r": -0.038,
 "avg_r_net": -0.0487,
 "sum_r_net": -6.58,
 "profit_factor": 0.825,
 "max_drawdown_r": 14.95,
 "net_inr": -231693.71,
 "costs_inr": 32081.73,
 "avg_hold_days": 5.3,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": 0.0234
  },
  "2021": {
   "trades": 29,
   "avg_r_net": 0.1197
  },
  "2022": {
   "trades": 26,
   "avg_r_net": -0.1638
  },
  "2023": {
   "trades": 24,
   "avg_r_net": -0.1527
  },
  "2024": {
   "trades": 22,
   "avg_r_net": 0.0291
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.1547
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
