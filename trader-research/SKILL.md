---
name: trader-research
description: >-
  Research Assistant for the INDIA QUANT system. Reads the structured research
  outputs (the hash-chained experiment registry, strategy statuses, the tester
  validation results, the forward tracker and the paper account) and explains
  where things stand: which strategies passed or failed which gate and why,
  whether the tester itself has been validated, what the forward period shows,
  and what the paper account holds. Read-only: it never runs a backtest, moves
  a status or places an order. Use when the user says "how is the research
  going", "which strategy is closest", "why was X rejected", "is anything
  ready for paper trading", "show the forward results", "what's in the paper
  account", or "summarise the system".
argument-hint: "summary | strategy <id> | forward"
---

# trader-research

Answers questions about the research system from its own records, never from memory or guesswork.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives). The data folder defaults to `../qdata` beside the
repository, or `INDIA_QUANT_DATA`.

```bash
python3 "${CLAUDE_SKILL_DIR}/research.py" summary
python3 "${CLAUDE_SKILL_DIR}/research.py" strategy lowvol_momentum
python3 "${CLAUDE_SKILL_DIR}/research.py" forward
```

## How to answer

- Quote the records: status, the failed checks by name, trade counts, average net R. Say which period a number comes from:
  development (backtest), validation, holdout, forward (after 2026-11-02, evidence only) or paper.
- A REJECTED strategy is rejected. Its forward results are evidence for a future, pre-registered decision. They are not a
  reason to trade it now.
- Never describe a backtest or forward number as expected profit. With no strategy past its holdout, the honest answer to "can
  this make money" is that nothing has been shown to, yet.
- To refresh the forward and paper sections: `python -m india_quant.live daily --root ../qdata`.

## What each output means

**`summary`** prints three blocks.

1. *Strategies by status.* RESEARCH means defined and not yet run. REJECTED means it failed a gate, and the failure is final for
   that version. VALIDATION means it passed validation and has not used its single holdout look. PAPER_APPROVED and PAPER_ACTIVE
   are the only statuses the paper broker accepts.
2. *Tester validation.* Each study planted a known truth in synthetic markets (a real edge, noise, a loser, a look-ahead cheat,
   a survivors-only universe, wrong costs, impossible fills, a knife-edge parameter) and checked that the gates got it right. A
   study's criteria were committed before it ran. "all met" refers to the synthetic criteria; real-data findings, such as the
   F6 volume finding, are in `BACKTEST_VALIDATION.md`.
3. *Forward tracker.* Data from 2026-11-02 on, which no strategy was designed on. Closed trades, average net R, positions open now
   and the signals for the next session.

**`strategy <id>`** lists every recorded run of one strategy, oldest first, with the checks it failed by name. The registry is
hash-chained, so a run cannot be quietly removed or edited.

**`forward`** prints the latest daily report's forward table and the paper account.

## Reading a rejection

| failed check | plain meaning |
| --- | --- |
| average net R, profit factor | it lost money after costs in the development period |
| bootstrap lower 5 % | the average could plausibly be zero or negative: not enough evidence |
| costs x2, slippage | it only works if costs are as low as modelled |
| walk-forward out of sample | it did not hold up on the parts of history it was not tuned on |
| parameter neighbours positive | small changes to its settings break it: probably fitted to noise |
| PBO (CSCV) | the best setting in one period tends to be a poor one in the next |
| both universe halves, without the 5 best stocks | the result depends on a few stocks or one kind of stock |
| no look-ahead, no survivorship gap, costs reconcile, fills realistic | the test itself would have been wrong: the result cannot be trusted |

## What not to do

- Do not suggest re-running a rejected strategy with tweaked settings on the same data. That is how backtests lie.
- Do not present forward or backtest R as a forecast.
- Do not change `config/research/protocol.json`, `research/strategy_status.json` or the registry from this skill.
