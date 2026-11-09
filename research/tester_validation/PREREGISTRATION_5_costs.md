# Tester validation 5: incorrect transaction costs

Written and committed on 2026-11-10 **before this study was run**. Phase 1, item 6 of the master directive.

**The problem.** Costs are charged in one place, `india_quant/costs.py`, from the dated rates in `config/costs/zerodha_nse.json`. Until
now nothing checked that what the engines charge is right. The gate already makes a strategy survive costs × 2, but if the schedule
dropped STT, or an engine charged a trade as the wrong segment, skipped the roll orders or forgot to subtract costs, every check would
run on wrong numbers and no check would notice.

## What changes in the gate (protocol v12)

`india_quant/research/cost_check.py` holds an **independent reference**: Zerodha's charges with the rates written out in its own code, not
read from the schedule. The development gate gains **costs reconcile** for cash and futures strategies. Every trade is re-priced: the
segment it should be charged as (a same-day round trip is intraday, otherwise delivery), every order it needed (both ends, and both legs of
every futures roll, at real contract prices), and the net and net R after subtracting them. Tolerance is ₹0.011 a trade and 0.00011 R,
the engines' rounding. This adds a way to fail and loosens nothing. **Options are not covered:** their trade records do not keep each
leg's fill, so a trade cannot be re-priced. Their order costs are still covered by the sweep (C1).

## Done before writing this (no strategy results)

- The sweep (C1) was run once while writing the reference: clean, 5,248 orders, worst difference ₹1.3e-15.
- The trap's edge was calibrated on seed 9999, not used below: costs come to about 0.067 R a trade; an edge of 0.4 % gives about +0.05 R
  before costs and −0.015 R after.
- The fault harness was smoke-tested on seed 9999 with five faults.

## The tests

**Sweep.** `india_quant.costs.order_costs` against the reference for 4 segments × 2 sides × 82 dates (every date a rate starts, the day
before it, and the first of every month to December 2026) × 8 order values (₹0 to ₹50 lakh, both sides of the ₹66,667 brokerage cap).

**Worked by hand** (rates from the schedule's sources):

| order | arithmetic | total |
| --- | --- | --- |
| delivery buy ₹1,00,000, 2025-01-15 | STT 100 + exchange 3.07 + SEBI 0.10 + stamp 15 + GST 18 % of 3.17 = 0.5706 | ₹118.7406 |
| intraday sell ₹2,00,000, 2025-01-15 | brokerage 20 (cap) + STT 50 + exchange 6.14 + SEBI 0.20 + GST 18 % of 26.34 = 4.7412 | ₹81.0812 |
| futures sell ₹10,00,000, 2023-06-01 | brokerage 20 + STT 125 + exchange 20 + SEBI 1 + GST 18 % of 41 = 7.38 | ₹173.38 |
| options buy, premium ₹5,000, 2022-03-10 | brokerage 20 + exchange 2.650005 + SEBI 0.005 + stamp 0.15 + GST 18 % of 22.655005 | ₹26.882906 |

**Planted faults** (`research/tester_validation/run_costs.py`). Eleven in the schedule: intraday STT missing; delivery STT on sells only;
delivery stamp duty on both sides; GST not charged on the exchange fee; the cash exchange rate from 2024-10-01 a tenth of its value; no
DP charge; no SEBI fee; no cap on intraday brokerage; the October 2024 futures STT rise dated six months late; no futures stamp duty; no
costs at all. Three in the engines: every cash trade charged as delivery; costs computed but not subtracted; futures roll orders not
charged. Each is tried with the sweep, on a synthetic cash market (seed 5000, `syn_event`, edge 0.4 %), and, where it touches futures,
on the real development futures data with `fut_tsmom` and `fut_turn_of_month` (no P&L is reported).

**The trap.** `syn_event` on seeds 5000 to 5004 with a 0.4 % edge: profitable before costs, not after. Judged with correct costs, and with
the "no costs at all" fault.

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| C1 | The cost engine equals the reference on the whole sweep | no component differs by more than ₹0.000001 |
| C2 | The engine matches the four hand-worked orders | 4 of 4, within ₹0.01 |
| C3 | Every planted fault that changes any cost is caught, by the sweep or by the gate | all observable faults; one that changes nothing is reported, not counted |
| C4 | No gate run in which a fault changed a trade's cost leaves it unflagged | none |
| C5 | With correct costs, the reconciliation is clean on every run | fault baselines and the 5 trap seeds |
| C6 | The cost-only strategy fails with correct costs, and the no-costs fault is flagged | 5 of 5 each |
| C7 | Repeats exactly | identical in a new process |
| C8 | Real data reconciles clean | every cash and futures strategy, development period, recorded in research/experiments.jsonl |
| C9 | The earlier synthetic validations still meet their criteria with the check in the gate | T1 to T6, L1 to L5, V1 to V4 |

Reported without a pass mark: on how many trap seeds the no-costs fault lets the strategy through every performance check.

## Limits, known in advance

- **The reference uses the same published rates as the schedule.** It catches coding and table mistakes, not a wrong rate copied from
  the source. Most rates are graded `secondary` in the schedule; that stays a data-quality item.
- **Options trades are not reconciled trade by trade.**
- **Costs the schedule does not model are not tested:** exercise and assignment STT, DP charged per scrip per day rather than per sell,
  and pre-July-2020 rates (no research uses them).
- **Slippage is not a cost here.** Whether fills are realistic is item 7.
