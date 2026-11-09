# Tester validation 6: unrealistic fills (item 7) and fragile parameters (item 8)

Written and committed on 2026-11-10 **before this study was run**. Script: `run_fills.py`.

## Item 7: fills (protocol v13)

The development gate gains **fills realistic** for cash and futures (`india_quant/research/fill_check.py`). Every trade is checked against
its bars:
- the entry is the open after the signal bar, plus slippage;
- the exit is inside its bar's range and at its rule's price (gap stop and gap target at the open, timed exit at the close...);
- no bar before the exit reached the stop;
- for stocks, both bars traded volume and the order is at most 1 % of it.

Futures have no volume in the data, and options are not covered (their records lack each leg's fill).

**Before writing this:** the audit was dry-run on synthetic seed 9999 and on 8 real strategies (about 15,800 trades), all clean. The fault
harness was smoke-tested on seed 9999.

**Faults planted.**
- Cash (synthetic seed 6000, `syn_event` and `syn_dip`):
  - entry at the signal bar's close;
  - entry at the day's low;
  - a gapped-through stop filled at the stop;
  - a timed exit at the day's high;
  - no slippage;
  - stops ignored;
  - orders beyond 1 % of volume (sizing × 10,000);
  - fills on zero-volume days (2 % of bars zeroed).
- Futures (real development data, `fut_tsmom` and `fut_turn_of_month`, no P&L reported): entry at the signal close, a gap stop filled at the stop, no slippage.
- **Trap:** a zero-edge `syn_event` (seeds 6000 to 6004), with entries at the day's low.

## Item 8: fragile parameters

A knife-edge market (seeds 6100 to 6109): 5 sessions after each volume event the price jumps 1.2 % overnight and gives it back the next night,
so only a hold of exactly 5 bars profits. `syn_event` has `max_bars` 5, and its grid has 4, 5 and 6. Nothing in the gate changes for item 8.

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| F1 | Correct fills audit clean | every baseline and trap run |
| F2 | Every run in which a fault changed a trade is flagged | all |
| F3 | Every fault caught on at least one run | all 8 cash and 3 futures faults |
| F4 | Impossible-fill trap flagged | 5 of 5 |
| F5 | Repeats | identical in a new process |
| F6 | Real cash and futures fills audit clean | 21 of 21 (`--real`) |
| P1 | Knife-edge strategy fully passes (development and validation) | at most 1 of 10 seeds |
| P2 | Earlier validations still meet their criteria under v13 | T1 to T6, L1 to L5, V1 to V4, C1 to C7 |

Reported without a pass mark:
- how often the trap passes every performance check;
- how often the knife passes development;
- which checks reject the knife.

## Limits

- The audit checks fills against daily bars: whether a stop inside the day filled at exactly the stop cannot be checked without intraday data.
- A 1 % participation limit is a modelling choice, not a measured market impact.
- The knife is one shape of fragility. A strategy fragile in a parameter outside its grid is not tested.
