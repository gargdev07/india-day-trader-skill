# momentum_12_1@1: reference stage

Experiment E00012, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 499 | yes |
| average net R | > 0.0 | 0.1572 | yes |
| profit factor (net) | >= 1.1 | 1.433 | yes |

```json
{
 "trades": 499,
 "win_rate": 0.495,
 "avg_r": 0.1907,
 "avg_r_net": 0.1572,
 "sum_r_net": 78.46,
 "profit_factor": 1.433,
 "max_drawdown_r": 23.45,
 "net_inr": 74795.66,
 "costs_inr": 15705.95,
 "avg_hold_days": 25.2,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.662
  },
  "2021": {
   "trades": 113,
   "avg_r_net": 0.2412
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.1601
  },
  "2023": {
   "trades": 109,
   "avg_r_net": 0.3337
  },
  "2024": {
   "trades": 112,
   "avg_r_net": -0.0798
  },
  "2025": {
   "trades": 48,
   "avg_r_net": 0.0292
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
