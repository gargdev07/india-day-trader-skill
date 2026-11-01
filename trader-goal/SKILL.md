---
name: trader-goal
description: >-
  Goal Planner for small Indian trading accounts. The user gives a money goal
  ("I have ₹3,000, I want to make ₹2,000, I can bear a ₹800 loss") and this
  skill turns it into rules (risk per trade, shares, one trade a day, stop
  trading at the target or the max loss), checks the arithmetic against what
  a trade on that account can really risk and what Zerodha's charges take,
  then backtests the goal on the real NSE signals from trader-backtest: a
  day-by-day replay plus 10,000 simulated accounts, giving the odds of
  reaching the target before the max loss. Use when the user says "I have X
  rupees", "I want to make Y", "turn 3000 into 5000", "my target is", "how
  much can I lose", "set a goal", "can I double my money", "is my target
  realistic", or before sizing a small account.
argument-hint: "--capital 3000 --target 2000 --max-loss 800"
---

# trader-goal

A money goal is a fair way to think, and an easy one to fool yourself with.
This skill does the arithmetic the user would rather skip: how much one trade
can really risk on their account, how many winning trades the target needs,
what charges take out of each one, and how often accounts with exactly these
rules reached the target on real past signals. It never promises the
target. When the odds are close to zero, it says so.

`${CLAUDE_SKILL_DIR}` below is this skill's folder (where this SKILL.md lives).

```bash
python3 "${CLAUDE_SKILL_DIR}/goal.py" plan --capital 3000 --target 2000 --max-loss 800
python3 "${CLAUDE_SKILL_DIR}/goal.py" backtest --capital 3000 --target 2000 --max-loss 800
python3 "${CLAUDE_SKILL_DIR}/goal.py" backtest --capital 3000 --target 2000 --max-loss 800 --leverage 5
```

It needs `trader/backtest.json` from `/trader-backtest` run with
`--all-signals` (every signal, so the goal can pick its own). Flags:
`--losers 4`, `--risk`, `--per-day 1`, `--days 250`, `--paths 10000`,
`--seed 19`, `--json`.

## The rules a goal becomes

- The account stops trading for good at +target (done) or -max loss (the
  loss the user said they can bear). Nothing after either.
- Risk per trade: max loss / 4 (`--losers`), so four losses in a row cannot
  end the account, and never more than the loss still allowed.
- Shares: risk per trade / stop distance, but never more than the account
  (x `--leverage`) can buy. Whole shares. One trade a day, the first signal
  the account can afford. Flat by 15:15.
- Costs at the trade's real size (Zerodha intraday charges).

## What `backtest` reports

1. **Replay**: the real signals, day by day in order, with these rules: did
   this account reach the target, hit the max loss, or neither?
2. **Futures**: 10,000 accounts, each living 250 sessions (about a year)
   built from real past sessions drawn at random (seed 19). The share that
   reached the target, hit the max loss, or neither; the median end balance;
   how long the winners took.

## Example: ₹3,000, target +₹2,000, max loss ₹800 (Nifty 50 signals, Aug 5 to Oct 30 2026)

`plan` says the hard part first: a typical stop is 0.54 % below the entry, so
₹3,000 of shares can only risk about ₹16 a trade, not the ₹200 planned. The
target is about 124 times that: 63 or more 2R winners. Costs are about ₹3 a
round trip, 0.20R a trade, win or lose. Many Nifty stocks cost more than
₹3,000 a share and cannot be bought at all.

```
1. Replay, day by day in order: NEITHER after 60 sessions and 60 trades; account ₹2,702 (-₹298).
2. 10,000 accounts, each 250 sessions drawn from that history (seed 19):
     reach the target     0.0 %
     hit the max loss    64.8 %
     neither             35.2 %
```

With 5x intraday leverage (MIS, borrowed money): target 0.3 %, max loss
91.0 %; the replay hit the max loss in 24 sessions. Leverage made the loss
come faster, because the rule lost money on average in this history.

What to tell the user: with this rule and this history, a +67 % target on
₹3,000 is out of reach, and the likely outcome is the max loss. What changes
the odds is a rule with a real edge after costs (none shown yet), more
capital per trade (costs are a smaller share), or a smaller target. Never
suggest leverage as the fix.

## Steps

1. Ask for the three numbers if missing: capital, target profit, max loss.
   Confirm the max loss is money they can lose without harm.
2. If `trader/backtest.json` is missing or not `--all-signals`, run
   `/trader-backtest run --all-signals` first.
3. Run `plan`, then `backtest`. Read back the reality check, the replay and
   the odds exactly as printed, with the seed and the dates.
4. If the target odds are under about 5 %, say plainly that the goal is not
   realistic with this rule, and why (risk per trade, costs, the rule's
   average R). Offer to re-run with a smaller target or a lower max loss.

## Rules

- Odds from about 60 sessions of one rule, without news. Not a forecast.
- Never promise the target, never call it likely unless the numbers say so.
- Never raise leverage, risk or trade count to make the odds look better.
- The max loss is final: once hit, the plan says stop.

## Safety

- Education and tooling, not financial advice. A goal plan is arithmetic, not a recommendation.
- Dry run by default (`"paper": true`): Zerodha Kite has no paper account, so nothing is sent to the
  broker until the user sets `"paper": false` in their own config. Going live is the user's decision.
- Nothing in this pack places an order except trader-broker, and only when all three hold: trader-risk
  passed that exact order today, the user typed an explicit yes for that one order in the chat, and the
  user clicked Allow once on Claude's own card for the Kite `place_order` call. Never set an order tool
  to "Always allow".
- Intraday (MIS) cash-market stocks only by default. No F&O, margin (MTF), short selling or leverage
  unless the config allows it and the user confirms.
- Kite login happens on Zerodha's own page (the connector's `login` tool). Never paste a password,
  TOTP, PIN, API key or access token into the chat.
