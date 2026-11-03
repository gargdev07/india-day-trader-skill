# volatility_expansion@1: development stage

Experiment E00020, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 10460 | yes |
| average net R | > 0.0 | -0.042 | **no** |
| profit factor (net) | >= 1.1 | 0.921 | **no** |

```json
{
 "trades": 10460,
 "win_rate": 0.4238,
 "avg_r": 0.0443,
 "avg_r_net": -0.042,
 "sum_r_net": -439.82,
 "profit_factor": 0.921,
 "max_drawdown_r": 638.88,
 "net_inr": -418796.75,
 "costs_inr": 883108.72,
 "avg_hold_days": 4.0,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1049,
   "avg_r_net": 0.0503
  },
  "2021": {
   "trades": 1974,
   "avg_r_net": -0.0688
  },
  "2022": {
   "trades": 1908,
   "avg_r_net": -0.1263
  },
  "2023": {
   "trades": 2038,
   "avg_r_net": -0.0164
  },
  "2024": {
   "trades": 1862,
   "avg_r_net": 0.0104
  },
  "2025": {
   "trades": 1629,
   "avg_r_net": -0.0624
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
