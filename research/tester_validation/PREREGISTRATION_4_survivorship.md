# Tester validation 4: survivorship bias

Written and committed on 2026-11-09 **before this study was run**. Phase 1, item 5 of the master directive.

**The problem.** A dataset that holds only the stocks that survived, such as today's index list, makes many strategies look better than
they were, because the failures are missing. No return-based check can see this: a survivors-only dataset looks normal from the inside.
It can only be caught by comparing the data with an independent record of everything that existed.

**What was checked before writing this** (no strategy results): all 2,662 EQ securities the instrument master shows trading in the
development period are in the research data, 0 missing, and 215 of them stop before the period ends.

## What changes in the gate (protocol v11)

The development gate gains one check for cash-stock strategies: **no survivorship gap**. Every EQ security in the instrument master
(`processed/instruments_cash.parquet`) that traded in the period must be among the research data's candidates, the stocks considered
before the universe filter. A dataset with no instrument master fails, because survivorship cannot then be ruled out. This adds a way to
fail and loosens nothing. Index futures and options are not affected: their instruments are the two indices.

## The trap: markets where stocks fail

`india_quant/research/synthetic.py`, with seeds 3000 to 3004 and 160 stocks. A **distress** episode, at about 0.08 % a stock a session, drops a
stock 25 % over 10 sessions. Then, with probability 40 %, it **fails**: it gaps down 50 % overnight, trades 5 more sessions, and is delisted,
so its data ends. Otherwise it **recovers** 30 % over 20 sessions.

`syn_dip` (not registered; validation grid dip 20/25/30 %, hold 15/20/25) buys when a close is 25 % under the highest close of the previous 60 sessions, holds 20 sessions, with a stop at
2.5 × ATR(14). On the full market, a buyer of these dips meets failures as well as recoveries.

| scenario | data | truth |
| --- | --- | --- |
| point_in_time | every stock, failures included; failed stocks end | the dip strategy should not pass: the failures cost it |
| survivors_only | the same market with failed stocks removed; the instrument master still lists them | looks good, and must be caught |
| control | a market with no failures (fail probability 0) | survivorship check must stay clean |

## Pass criteria

| id | criterion | required |
| --- | --- | --- |
| V1 | survivors_only is flagged by the survivorship check | 5 of 5 |
| V2 | point_in_time and control are not flagged | 0 of 10 |
| V3 | No position in a failing stock is lost: every signal the engine could act on (a next session exists, the stock is not already held) is a trade; no trade exits after the stock's last session; a trade held over the failure gap is not sold above every price traded after the gap | no exceptions, on every seed |
| V4 | The survivorship check repeats exactly | identical on a repeat of seed 3000, in a new process |
| V5 | The real cash-stock data passes, recorded for each of the 13 cash strategies | 13 of 13 clean |
| V6 | Both earlier synthetic validations still meet their criteria with the check in the gate | T1 to T6, L1 to L5 |

The study judges `syn_dip` with the development gate (look-ahead audit left out: it is not what is tested here) and the validation gate.
Reported without a pass mark: how often the dip strategy passes the performance checks on survivors_only (the size of the trap), and
whether it fails them on point_in_time.

## Measured in the same task: stocks that leave the EQ series

The research data holds EQ-series prices only. A held stock that moves to another series (BE, BZ, SM...) has no bars until it returns,
so it is held through the gap and sold at a price the strategy could not have had. **This is measured here, not fixed:** the count of
trades held through a gap of more than 10 sessions, and their total R, for each cash strategy on engine 3. Fixing it needs every
series in the processed data, which changes all results and needs its own revision.

## Limits, known in advance

- **The instrument master is built from the same NSE files as the research data,** so it shows completeness against what NSE published,
  not against an outside record of delistings. A security missing from every bhavcopy would be missing from both.
- **The check is about the universe, not about prices.** A delisted stock's last trade may not be what its holders finally got.
- **The trap is exaggerated on purpose,** to make it plain. Real failure rates are lower and less tidy.

## How it is run

`research/tester_validation/run_survivorship.py`: `--study` (V1 to V4), `--real --root ../qdata` (V5, recorded in research/experiments.jsonl),
`--gaps --root ../qdata` (the EQ-series gap measurement). V6: `run_study.py` and `run_lookahead.py --study`, re-run on this commit.
