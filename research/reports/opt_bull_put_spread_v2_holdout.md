# opt_bull_put_spread@2: holdout stage

Experiment E00327, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 15 | 8 | **no** |
| average net R | > 0 | 0.0523 | yes |
| costs x1.5 | avg net R > 0 | 0.049 | yes |

```json
{
 "base": {
  "trades": 8,
  "win_rate": 0.875,
  "avg_r": 0.059,
  "avg_r_net": 0.0523,
  "sum_r_net": 0.42,
  "profit_factor": 2.705,
  "max_drawdown_r": 0.25,
  "net_inr": 6694.8,
  "costs_inr": 1060.36,
  "avg_hold_days": 12.2,
  "data_ended": 0,
  "by_year": {
   "2025": {
    "trades": 6,
    "avg_r_net": 0.0967
   },
   "2026": {
    "trades": 2,
    "avg_r_net": -0.0809
   }
  },
  "performance": {
   "trades": 8,
   "period": [
    "2025-11-01",
    "2026-10-30"
   ],
   "sharpe": 0.982,
   "sortino": 1.705,
   "recovery_factor": 1.705,
   "worst_trade_r": -0.2454,
   "tail_loss_5pct_r": -0.2454,
   "worst_month_r": -0.245,
   "round_trips_per_year": 8.0,
   "turnover_inr_per_year": 323315.0,
   "cost_to_gross_profit": 0.0776,
   "cost_to_total_gross": 0.1367,
   "exposure": 0.1923,
   "avg_open_positions": 0.291,
   "max_consecutive_losses": 1,
   "positive_months": 0.3333,
   "monthly": {
    "2025-11": {
     "trades": 2,
     "sum_r_net": 0.194,
     "net_inr": 3922.37
    },
    "2025-12": {
     "trades": 2,
     "sum_r_net": 0.221,
     "net_inr": 4418.23
    },
    "2026-01": {
     "trades": 2,
     "sum_r_net": 0.166,
     "net_inr": 2425.11
    },
    "2026-02": {
     "trades": 1,
     "sum_r_net": -0.245,
     "net_inr": -6040.51
    },
    "2026-03": {
     "trades": 1,
     "sum_r_net": 0.084,
     "net_inr": 1969.6
    },
    "2026-04": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-06": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-08": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-09": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2026-10": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    }
   }
  },
  "unfilled_attempts": 0,
  "stale_legs": 0
 },
 "stressed": {
  "trades": 8,
  "win_rate": 0.875,
  "avg_r": 0.059,
  "avg_r_net": 0.049,
  "sum_r_net": 0.39,
  "profit_factor": 2.579,
  "max_drawdown_r": 0.25,
  "net_inr": 6164.62,
  "costs_inr": 1590.54,
  "avg_hold_days": 12.2,
  "data_ended": 0,
  "by_year": {
   "2025": {
    "trades": 6,
    "avg_r_net": 0.0936
   },
   "2026": {
    "trades": 2,
    "avg_r_net": -0.0851
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled.
