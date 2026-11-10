# rvol_breakout@1: revision_development stage

Experiment E00254, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 3453 | yes |
| average net R | > 0.0 | -0.0275 | **no** |
| profit factor (net) | >= 1.1 | 0.952 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 3453,
 "win_rate": 0.4078,
 "avg_r": 0.0363,
 "avg_r_net": -0.0275,
 "sum_r_net": -94.82,
 "profit_factor": 0.952,
 "max_drawdown_r": 221.61,
 "net_inr": -94624.58,
 "costs_inr": 214069.52,
 "avg_hold_days": 7.4,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 423,
   "avg_r_net": 0.0043
  },
  "2021": {
   "trades": 700,
   "avg_r_net": 0.1337
  },
  "2022": {
   "trades": 548,
   "avg_r_net": -0.1136
  },
  "2023": {
   "trades": 766,
   "avg_r_net": 0.0309
  },
  "2024": {
   "trades": 638,
   "avg_r_net": -0.102
  },
  "2025": {
   "trades": 378,
   "avg_r_net": -0.2288
  }
 },
 "performance": {
  "trades": 3453,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.341,
  "sortino": -0.476,
  "recovery_factor": -0.428,
  "worst_trade_r": -3.7034,
  "tail_loss_5pct_r": -1.3404,
  "worst_month_r": -41.487,
  "round_trips_per_year": 647.1,
  "turnover_inr_per_year": 29286212.0,
  "cost_to_gross_profit": 0.1116,
  "cost_to_total_gross": 1.7922,
  "exposure": 0.9944,
  "avg_open_positions": 14.908,
  "max_consecutive_losses": 38,
  "positive_months": 0.4219,
  "monthly": {
   "2020-07": {
    "trades": 60,
    "sum_r_net": -5.927,
    "net_inr": -5545.96
   },
   "2020-08": {
    "trades": 117,
    "sum_r_net": -8.669,
    "net_inr": -8390.45
   },
   "2020-09": {
    "trades": 40,
    "sum_r_net": -10.608,
    "net_inr": -10444.41
   },
   "2020-10": {
    "trades": 35,
    "sum_r_net": -2.077,
    "net_inr": -2225.4
   },
   "2020-11": {
    "trades": 74,
    "sum_r_net": 30.309,
    "net_inr": 29603.63
   },
   "2020-12": {
    "trades": 87,
    "sum_r_net": -12.17,
    "net_inr": -11724.72
   },
   "2021-01": {
    "trades": 55,
    "sum_r_net": 13.854,
    "net_inr": 14033.78
   },
   "2021-02": {
    "trades": 70,
    "sum_r_net": 30.114,
    "net_inr": 29506.13
   },
   "2021-03": {
    "trades": 32,
    "sum_r_net": -2.544,
    "net_inr": -2040.57
   },
   "2021-04": {
    "trades": 40,
    "sum_r_net": 16.886,
    "net_inr": 16926.66
   },
   "2021-05": {
    "trades": 65,
    "sum_r_net": 4.48,
    "net_inr": 3860.96
   },
   "2021-06": {
    "trades": 78,
    "sum_r_net": 5.847,
    "net_inr": 6197.79
   },
   "2021-07": {
    "trades": 84,
    "sum_r_net": 10.322,
    "net_inr": 9623.35
   },
   "2021-08": {
    "trades": 69,
    "sum_r_net": -7.2,
    "net_inr": -7445.4
   },
   "2021-09": {
    "trades": 85,
    "sum_r_net": 20.595,
    "net_inr": 20101.98
   },
   "2021-10": {
    "trades": 64,
    "sum_r_net": 15.004,
    "net_inr": 14964.81
   },
   "2021-11": {
    "trades": 36,
    "sum_r_net": -11.952,
    "net_inr": -11814.67
   },
   "2021-12": {
    "trades": 21,
    "sum_r_net": 1.94,
    "net_inr": 2036.75
   },
   "2022-01": {
    "trades": 82,
    "sum_r_net": -10.752,
    "net_inr": -10279.75
   },
   "2022-02": {
    "trades": 24,
    "sum_r_net": -8.257,
    "net_inr": -8087.1
   },
   "2022-03": {
    "trades": 26,
    "sum_r_net": -5.828,
    "net_inr": -5506.1
   },
   "2022-04": {
    "trades": 62,
    "sum_r_net": 4.386,
    "net_inr": 4500.85
   },
   "2022-05": {
    "trades": 16,
    "sum_r_net": -15.81,
    "net_inr": -15481.0
   },
   "2022-06": {
    "trades": 18,
    "sum_r_net": -12.915,
    "net_inr": -12903.25
   },
   "2022-07": {
    "trades": 41,
    "sum_r_net": 12.941,
    "net_inr": 12203.97
   },
   "2022-08": {
    "trades": 98,
    "sum_r_net": 16.721,
    "net_inr": 16118.27
   },
   "2022-09": {
    "trades": 55,
    "sum_r_net": 0.833,
    "net_inr": 624.75
   },
   "2022-10": {
    "trades": 15,
    "sum_r_net": -0.004,
    "net_inr": 59.53
   },
   "2022-11": {
    "trades": 67,
    "sum_r_net": -16.621,
    "net_inr": -15271.6
   },
   "2022-12": {
    "trades": 53,
    "sum_r_net": -19.554,
    "net_inr": -18752.51
   },
   "2023-01": {
    "trades": 33,
    "sum_r_net": -11.168,
    "net_inr": -10839.82
   },
   "2023-02": {
    "trades": 34,
    "sum_r_net": -21.21,
    "net_inr": -20880.85
   },
   "2023-03": {
    "trades": 29,
    "sum_r_net": -13.673,
    "net_inr": -13505.24
   },
   "2023-04": {
    "trades": 31,
    "sum_r_net": 1.017,
    "net_inr": 1079.6
   },
   "2023-05": {
    "trades": 68,
    "sum_r_net": 20.347,
    "net_inr": 19469.79
   },
   "2023-06": {
    "trades": 78,
    "sum_r_net": 29.618,
    "net_inr": 28891.91
   },
   "2023-07": {
    "trades": 86,
    "sum_r_net": -3.608,
    "net_inr": -3248.95
   },
   "2023-08": {
    "trades": 71,
    "sum_r_net": -16.273,
    "net_inr": -16180.36
   },
   "2023-09": {
    "trades": 81,
    "sum_r_net": 0.971,
    "net_inr": 58.32
   },
   "2023-10": {
    "trades": 43,
    "sum_r_net": -20.588,
    "net_inr": -19840.73
   },
   "2023-11": {
    "trades": 54,
    "sum_r_net": 20.679,
    "net_inr": 20308.09
   },
   "2023-12": {
    "trades": 132,
    "sum_r_net": 27.288,
    "net_inr": 26580.79
   },
   "2024-01": {
    "trades": 83,
    "sum_r_net": 7.071,
    "net_inr": 6264.55
   },
   "2024-02": {
    "trades": 54,
    "sum_r_net": 26.549,
    "net_inr": 25884.15
   },
   "2024-03": {
    "trades": 26,
    "sum_r_net": -13.038,
    "net_inr": -12623.11
   },
   "2024-04": {
    "trades": 52,
    "sum_r_net": 2.591,
    "net_inr": 2425.14
   },
   "2024-05": {
    "trades": 88,
    "sum_r_net": -9.561,
    "net_inr": -10351.77
   },
   "2024-06": {
    "trades": 60,
    "sum_r_net": -13.516,
    "net_inr": -13600.41
   },
   "2024-07": {
    "trades": 72,
    "sum_r_net": 8.573,
    "net_inr": 8027.75
   },
   "2024-08": {
    "trades": 52,
    "sum_r_net": -7.599,
    "net_inr": -7928.64
   },
   "2024-09": {
    "trades": 57,
    "sum_r_net": 2.672,
    "net_inr": 2050.48
   },
   "2024-10": {
    "trades": 44,
    "sum_r_net": -41.487,
    "net_inr": -40386.53
   },
   "2024-11": {
    "trades": 18,
    "sum_r_net": -9.012,
    "net_inr": -8662.64
   },
   "2024-12": {
    "trades": 53,
    "sum_r_net": -7.926,
    "net_inr": -8316.5
   },
   "2025-01": {
    "trades": 19,
    "sum_r_net": -12.291,
    "net_inr": -11219.14
   },
   "2025-02": {
    "trades": 24,
    "sum_r_net": -19.987,
    "net_inr": -18942.8
   },
   "2025-03": {
    "trades": 16,
    "sum_r_net": -2.351,
    "net_inr": -2214.57
   },
   "2025-04": {
    "trades": 34,
    "sum_r_net": -24.177,
    "net_inr": -23788.15
   },
   "2025-05": {
    "trades": 53,
    "sum_r_net": -2.945,
    "net_inr": -2769.74
   },
   "2025-06": {
    "trades": 55,
    "sum_r_net": -22.173,
    "net_inr": -21262.41
   },
   "2025-07": {
    "trades": 56,
    "sum_r_net": -6.392,
    "net_inr": -7052.73
   },
   "2025-08": {
    "trades": 24,
    "sum_r_net": -7.916,
    "net_inr": -7757.94
   },
   "2025-09": {
    "trades": 59,
    "sum_r_net": 1.195,
    "net_inr": 1060.32
   },
   "2025-10": {
    "trades": 45,
    "sum_r_net": 10.152,
    "net_inr": 10197.24
   }
  }
 },
 "survivorship_check": {
  "clean": true,
  "reason": "",
  "missing_total": 0,
  "missing_shown": [],
  "master_symbols": 2662,
  "candidates": 2891,
  "ended_symbols": 215
 },
 "fill_audit": {
  "clean": true,
  "checked": 3453,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 3453,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "rvol_breakout@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 786,
  "values_compared": 4907842,
  "engine_trades_compared": 37456
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
