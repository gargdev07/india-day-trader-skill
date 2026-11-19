# mom2_plain@1: holdout stage

Experiment E00347, 2026-11-20. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 20 | 64 | yes |
| average net R | > 0 | 1.4276 | yes |
| costs x1.5 | avg net R > 0 | 1.4074 | yes |

```json
{
 "base": {
  "trades": 64,
  "win_rate": 0.5,
  "avg_r": 1.4679,
  "avg_r_net": 1.4276,
  "sum_r_net": 91.36,
  "profit_factor": 3.983,
  "max_drawdown_r": 8.2,
  "net_inr": 85769.83,
  "costs_inr": 2402.92,
  "avg_hold_days": 76.7,
  "data_ended": 14,
  "by_year": {
   "2025": {
    "trades": 20,
    "avg_r_net": 2.7365
   },
   "2026": {
    "trades": 44,
    "avg_r_net": 0.8326
   }
  },
  "performance": {
   "trades": 64,
   "period": [
    "2025-11-01",
    "2026-10-30"
   ],
   "sharpe": 1.213,
   "sortino": 15.016,
   "recovery_factor": 11.137,
   "worst_trade_r": -2.8775,
   "tail_loss_5pct_r": -2.2205,
   "worst_month_r": -4.27,
   "round_trips_per_year": 64.2,
   "turnover_inr_per_year": 1287872.0,
   "cost_to_gross_profit": 0.0207,
   "cost_to_total_gross": 0.0273,
   "exposure": 0.9918,
   "avg_open_positions": 13.659,
   "max_consecutive_losses": 5,
   "positive_months": 0.5833,
   "monthly": {
    "2025-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-12": {
     "trades": 6,
     "sum_r_net": -0.721,
     "net_inr": -876.0
    },
    "2026-01": {
     "trades": 6,
     "sum_r_net": 2.99,
     "net_inr": 2925.62
    },
    "2026-02": {
     "trades": 8,
     "sum_r_net": -4.27,
     "net_inr": -3778.21
    },
    "2026-03": {
     "trades": 4,
     "sum_r_net": 0.613,
     "net_inr": 579.15
    },
    "2026-04": {
     "trades": 3,
     "sum_r_net": -4.181,
     "net_inr": -4057.08
    },
    "2026-05": {
     "trades": 3,
     "sum_r_net": 1.528,
     "net_inr": 1507.83
    },
    "2026-06": {
     "trades": 2,
     "sum_r_net": 7.197,
     "net_inr": 7070.92
    },
    "2026-07": {
     "trades": 3,
     "sum_r_net": 11.443,
     "net_inr": 8616.49
    },
    "2026-08": {
     "trades": 3,
     "sum_r_net": 2.407,
     "net_inr": 1379.52
    },
    "2026-09": {
     "trades": 5,
     "sum_r_net": -0.884,
     "net_inr": -824.95
    },
    "2026-10": {
     "trades": 21,
     "sum_r_net": 75.242,
     "net_inr": 73226.54
    }
   }
  }
 },
 "stressed": {
  "trades": 64,
  "win_rate": 0.5,
  "avg_r": 1.4679,
  "avg_r_net": 1.4074,
  "sum_r_net": 90.07,
  "profit_factor": 3.884,
  "max_drawdown_r": 8.51,
  "net_inr": 84568.36,
  "costs_inr": 3604.39,
  "avg_hold_days": 76.7,
  "data_ended": 14,
  "by_year": {
   "2025": {
    "trades": 20,
    "avg_r_net": 2.716
   },
   "2026": {
    "trades": 44,
    "avg_r_net": 0.8125
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled.
