# opt_tsmom_debit_spread@1: revision_development stage

Experiment E00123, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 68 | **no** |
| average net R | > 0.0 | -0.2235 | **no** |
| profit factor (net) | >= 1.1 | 0.579 | **no** |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 68,
 "win_rate": 0.3235,
 "avg_r": -0.207,
 "avg_r_net": -0.2235,
 "sum_r_net": -15.2,
 "profit_factor": 0.579,
 "max_drawdown_r": 16.76,
 "net_inr": -182064.37,
 "costs_inr": 7930.32,
 "avg_hold_days": 19.5,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 11,
   "avg_r_net": -0.2775
  },
  "2021": {
   "trades": 12,
   "avg_r_net": 0.3005
  },
  "2022": {
   "trades": 12,
   "avg_r_net": -0.4777
  },
  "2023": {
   "trades": 12,
   "avg_r_net": -0.0594
  },
  "2024": {
   "trades": 11,
   "avg_r_net": -0.2344
  },
  "2025": {
   "trades": 10,
   "avg_r_net": -0.6729
  }
 },
 "performance": {
  "trades": 68,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.86,
  "sortino": -1.122,
  "recovery_factor": -0.907,
  "worst_trade_r": -1.0148,
  "tail_loss_5pct_r": -1.0114,
  "worst_month_r": -1.884,
  "round_trips_per_year": 12.7,
  "turnover_inr_per_year": 326007.0,
  "cost_to_gross_profit": 0.0544,
  "cost_to_total_gross": null,
  "exposure": 0.6757,
  "avg_open_positions": 0.714,
  "max_consecutive_losses": 9,
  "positive_months": 0.3438,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": -1.368,
    "net_inr": -11967.94
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -1.504,
    "net_inr": -17494.75
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.429,
    "net_inr": 7547.38
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -1.884,
    "net_inr": -15878.83
   },
   "2020-11": {
    "trades": 1,
    "sum_r_net": -1.007,
    "net_inr": -8295.0
   },
   "2020-12": {
    "trades": 1,
    "sum_r_net": 1.26,
    "net_inr": 8409.95
   },
   "2021-01": {
    "trades": 1,
    "sum_r_net": 1.02,
    "net_inr": 8517.84
   },
   "2021-02": {
    "trades": 1,
    "sum_r_net": 1.478,
    "net_inr": 14726.72
   },
   "2021-03": {
    "trades": 1,
    "sum_r_net": -0.938,
    "net_inr": -8244.83
   },
   "2021-04": {
    "trades": 1,
    "sum_r_net": -0.952,
    "net_inr": -6722.72
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": -0.577,
    "net_inr": -5963.4
   },
   "2021-06": {
    "trades": 1,
    "sum_r_net": 0.379,
    "net_inr": 2670.33
   },
   "2021-07": {
    "trades": 1,
    "sum_r_net": -0.155,
    "net_inr": -892.56
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": 1.329,
    "net_inr": 6655.62
   },
   "2021-09": {
    "trades": 1,
    "sum_r_net": 0.99,
    "net_inr": 5350.56
   },
   "2021-10": {
    "trades": 1,
    "sum_r_net": 3.013,
    "net_inr": 10061.6
   },
   "2021-11": {
    "trades": 1,
    "sum_r_net": -0.743,
    "net_inr": -3905.89
   },
   "2021-12": {
    "trades": 1,
    "sum_r_net": -0.924,
    "net_inr": -5659.76
   },
   "2022-01": {
    "trades": 1,
    "sum_r_net": 0.707,
    "net_inr": 5249.09
   },
   "2022-02": {
    "trades": 1,
    "sum_r_net": -0.156,
    "net_inr": -1523.47
   },
   "2022-03": {
    "trades": 1,
    "sum_r_net": 1.164,
    "net_inr": 10770.97
   },
   "2022-04": {
    "trades": 1,
    "sum_r_net": -0.732,
    "net_inr": -6611.58
   },
   "2022-05": {
    "trades": 1,
    "sum_r_net": -1.009,
    "net_inr": -9124.18
   },
   "2022-06": {
    "trades": 1,
    "sum_r_net": -1.009,
    "net_inr": -10077.26
   },
   "2022-07": {
    "trades": 1,
    "sum_r_net": -0.995,
    "net_inr": -9284.58
   },
   "2022-08": {
    "trades": 1,
    "sum_r_net": 0.848,
    "net_inr": 7412.88
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": -0.286,
    "net_inr": -2103.22
   },
   "2022-10": {
    "trades": 1,
    "sum_r_net": -0.983,
    "net_inr": -7884.25
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": -0.984,
    "net_inr": -5563.16
   },
   "2022-12": {
    "trades": 1,
    "sum_r_net": -1.013,
    "net_inr": -4800.22
   },
   "2023-01": {
    "trades": 1,
    "sum_r_net": -0.578,
    "net_inr": -3385.83
   },
   "2023-02": {
    "trades": 1,
    "sum_r_net": -0.946,
    "net_inr": -4864.59
   },
   "2023-03": {
    "trades": 1,
    "sum_r_net": -0.914,
    "net_inr": -4072.79
   },
   "2023-04": {
    "trades": 1,
    "sum_r_net": -0.817,
    "net_inr": -2888.45
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": -0.728,
    "net_inr": -2293.81
   },
   "2023-06": {
    "trades": 1,
    "sum_r_net": 0.47,
    "net_inr": 2299.93
   },
   "2023-07": {
    "trades": 1,
    "sum_r_net": 1.176,
    "net_inr": 5146.09
   },
   "2023-08": {
    "trades": 1,
    "sum_r_net": -0.59,
    "net_inr": -2463.47
   },
   "2023-09": {
    "trades": 1,
    "sum_r_net": 0.744,
    "net_inr": 3508.68
   },
   "2023-10": {
    "trades": 1,
    "sum_r_net": -0.573,
    "net_inr": -2986.4
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": 0.927,
    "net_inr": 4542.0
   },
   "2023-12": {
    "trades": 1,
    "sum_r_net": 1.433,
    "net_inr": 6791.96
   },
   "2024-01": {
    "trades": 1,
    "sum_r_net": -0.895,
    "net_inr": -5479.74
   },
   "2024-02": {
    "trades": 1,
    "sum_r_net": 0.447,
    "net_inr": 2999.82
   },
   "2024-03": {
    "trades": 1,
    "sum_r_net": -0.582,
    "net_inr": -3271.69
   },
   "2024-04": {
    "trades": 1,
    "sum_r_net": -0.925,
    "net_inr": -5080.56
   },
   "2024-05": {
    "trades": 1,
    "sum_r_net": 0.061,
    "net_inr": 308.48
   },
   "2024-06": {
    "trades": 1,
    "sum_r_net": 1.034,
    "net_inr": 9998.74
   },
   "2024-07": {
    "trades": 1,
    "sum_r_net": 0.67,
    "net_inr": 4259.51
   },
   "2024-08": {
    "trades": 1,
    "sum_r_net": -0.757,
    "net_inr": -3651.09
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": 0.032,
    "net_inr": 221.77
   },
   "2024-10": {
    "trades": 1,
    "sum_r_net": -1.015,
    "net_inr": -5469.09
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": -1.008,
    "net_inr": -8040.33
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": -0.536,
    "net_inr": -4076.21
   },
   "2025-01": {
    "trades": 1,
    "sum_r_net": -1.008,
    "net_inr": -7974.58
   },
   "2025-02": {
    "trades": 1,
    "sum_r_net": -0.957,
    "net_inr": -24291.23
   },
   "2025-03": {
    "trades": 1,
    "sum_r_net": -0.933,
    "net_inr": -14364.51
   },
   "2025-04": {
    "trades": 1,
    "sum_r_net": -0.926,
    "net_inr": -12642.62
   },
   "2025-05": {
    "trades": 1,
    "sum_r_net": -0.16,
    "net_inr": -4536.14
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": -0.642,
    "net_inr": -14960.53
   },
   "2025-07": {
    "trades": 1,
    "sum_r_net": 0.7,
    "net_inr": 11357.54
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": -0.846,
    "net_inr": -11766.4
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": -0.962,
    "net_inr": -14143.36
   },
   "2025-10": {
    "trades": 1,
    "sum_r_net": -0.996,
    "net_inr": -16170.81
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 1,
 "look_ahead_audit": {
  "strategy": "opt_tsmom_debit_spread@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 36915,
  "engine_trades_compared": 718
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
