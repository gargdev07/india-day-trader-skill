# fut_basis_carry@1: revision_development stage

Experiment E00280, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 128 | yes |
| average net R | > 0.0 | -0.1782 | **no** |
| profit factor (net) | >= 1.1 | 0.651 | **no** |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 128,
 "win_rate": 0.4062,
 "avg_r": -0.1655,
 "avg_r_net": -0.1782,
 "sum_r_net": -22.81,
 "profit_factor": 0.651,
 "max_drawdown_r": 23.21,
 "net_inr": -964818.8,
 "costs_inr": 42461.69,
 "avg_hold_days": 23.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 12,
   "avg_r_net": -0.5383
  },
  "2021": {
   "trades": 24,
   "avg_r_net": 0.03
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.3515
  },
  "2023": {
   "trades": 24,
   "avg_r_net": 0.0926
  },
  "2024": {
   "trades": 24,
   "avg_r_net": -0.1069
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.4142
  }
 },
 "performance": {
  "trades": 128,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.859,
  "sortino": -1.057,
  "recovery_factor": -0.982,
  "worst_trade_r": -1.1349,
  "tail_loss_5pct_r": -1.0705,
  "worst_month_r": -3.043,
  "round_trips_per_year": 24.0,
  "turnover_inr_per_year": 56646947.0,
  "cost_to_gross_profit": 0.0416,
  "cost_to_total_gross": null,
  "exposure": 0.8486,
  "avg_open_positions": 1.578,
  "max_consecutive_losses": 11,
  "positive_months": 0.3438,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 4,
    "sum_r_net": -1.634,
    "net_inr": -66689.98
   },
   "2020-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-10": {
    "trades": 4,
    "sum_r_net": -1.097,
    "net_inr": -31238.14
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -2.02,
    "net_inr": -62803.81
   },
   "2020-12": {
    "trades": 1,
    "sum_r_net": -1.014,
    "net_inr": -19923.42
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": -1.71,
    "net_inr": -44540.32
   },
   "2021-02": {
    "trades": 3,
    "sum_r_net": -3.043,
    "net_inr": -86540.41
   },
   "2021-03": {
    "trades": 1,
    "sum_r_net": -1.013,
    "net_inr": -46044.69
   },
   "2021-04": {
    "trades": 1,
    "sum_r_net": 0.012,
    "net_inr": 307.53
   },
   "2021-05": {
    "trades": 3,
    "sum_r_net": -0.294,
    "net_inr": -1558.95
   },
   "2021-06": {
    "trades": 1,
    "sum_r_net": -0.829,
    "net_inr": -41620.0
   },
   "2021-07": {
    "trades": 3,
    "sum_r_net": -1.043,
    "net_inr": -10434.92
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": 0.118,
    "net_inr": 2964.05
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 2.97,
    "net_inr": 57566.5
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 1.316,
    "net_inr": 21468.96
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": 2.15,
    "net_inr": 45163.07
   },
   "2021-12": {
    "trades": 3,
    "sum_r_net": 2.009,
    "net_inr": 41290.96
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": -1.639,
    "net_inr": -44492.67
   },
   "2022-02": {
    "trades": 3,
    "sum_r_net": -1.958,
    "net_inr": -52376.15
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -2.014,
    "net_inr": -77229.58
   },
   "2022-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-05": {
    "trades": 4,
    "sum_r_net": -1.922,
    "net_inr": -62588.78
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": -2.017,
    "net_inr": -62096.6
   },
   "2022-07": {
    "trades": 1,
    "sum_r_net": -1.009,
    "net_inr": -29010.83
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 1.054,
    "net_inr": 31876.17
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": -0.073,
    "net_inr": -4212.55
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -0.439,
    "net_inr": -20143.57
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": 1.381,
    "net_inr": 29769.89
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": -2.08,
    "net_inr": -44064.85
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": 1.663,
    "net_inr": 21788.62
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": 3.101,
    "net_inr": 58240.86
   },
   "2023-03": {
    "trades": 3,
    "sum_r_net": -1.494,
    "net_inr": -27179.46
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": -1.104,
    "net_inr": -26531.16
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": 0.901,
    "net_inr": 16577.66
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": 1.522,
    "net_inr": 19995.16
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": 2.28,
    "net_inr": 30583.49
   },
   "2023-08": {
    "trades": 4,
    "sum_r_net": -1.671,
    "net_inr": -23244.27
   },
   "2023-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-10": {
    "trades": 3,
    "sum_r_net": -1.768,
    "net_inr": -20395.86
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": 0.013,
    "net_inr": 359.23
   },
   "2023-12": {
    "trades": 3,
    "sum_r_net": 0.442,
    "net_inr": 9642.95
   },
   "2024-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": 1.105,
    "net_inr": 22769.05
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": 0.749,
    "net_inr": 15559.42
   },
   "2024-04": {
    "trades": 3,
    "sum_r_net": -1.133,
    "net_inr": -20118.55
   },
   "2024-05": {
    "trades": 3,
    "sum_r_net": -2.269,
    "net_inr": -35951.08
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": -2.066,
    "net_inr": -41484.14
   },
   "2024-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-08": {
    "trades": 3,
    "sum_r_net": -1.202,
    "net_inr": -25797.15
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": -1.076,
    "net_inr": -26490.08
   },
   "2024-10": {
    "trades": 1,
    "sum_r_net": 0.247,
    "net_inr": 4382.68
   },
   "2024-11": {
    "trades": 3,
    "sum_r_net": 1.88,
    "net_inr": 33103.65
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": -0.145,
    "net_inr": -4816.02
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": 1.343,
    "net_inr": 38015.84
   },
   "2025-02": {
    "trades": 3,
    "sum_r_net": 0.634,
    "net_inr": -11323.24
   },
   "2025-03": {
    "trades": 3,
    "sum_r_net": -1.307,
    "net_inr": -62141.39
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": -2.053,
    "net_inr": -111812.19
   },
   "2025-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": 0.502,
    "net_inr": 41390.51
   },
   "2025-07": {
    "trades": 4,
    "sum_r_net": -0.724,
    "net_inr": -23388.63
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": -1.064,
    "net_inr": -50769.38
   },
   "2025-09": {
    "trades": 3,
    "sum_r_net": -2.226,
    "net_inr": -105427.35
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -2.047,
    "net_inr": -83154.88
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_basis_carry@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 112,
  "values_compared": 109448,
  "engine_trades_compared": 1314
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
