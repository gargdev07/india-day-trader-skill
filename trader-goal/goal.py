#!/usr/bin/env python3
"""Goal planner for trader-goal: "I have Rs 3,000, I want Rs 2,000 more, I can lose Rs 800."
Turns a money goal into day-trade rules, checks the arithmetic, and backtests the goal on
real signals from trader-backtest. Standard library only.

    python3 goal.py plan --capital 3000 --target 2000 --max-loss 800
    python3 goal.py plan --capital 3000 --target 2000 --max-loss 800 --leverage 5
    python3 goal.py backtest --capital 3000 --target 2000 --max-loss 800        # replay + 10,000 futures
    python3 goal.py backtest ... --from trader/backtest.json --days 250 --seed 19 --json

The rules a goal becomes (all can be changed with flags):
  - The account stops trading for good when it is up `target` (the goal is met) or down
    `max-loss` (the loss you said you can bear). Nothing after that.
  - Risk per trade: max-loss / 4 by default (--losers 4), so four losing trades in a row
    cannot end the account; never more than the loss still allowed.
  - Shares: the risk per trade over the stop distance, but never more than the account
    (x --leverage) can buy, whole shares. On a small account the account is usually the
    limit, so the real risk per trade is much smaller than the planned one: `plan` says so.
  - One trade a day (--per-day), the first signal of the day the account can afford.

`plan` uses the signals in trader/backtest.json (run backtest.py run --all-signals first)
to say what a trade really risks and costs at this size. `backtest` does two things:
  1. Replay: walks the real signals day by day, in order, with these rules.
  2. Futures: 10,000 accounts, each living --days sessions (default 250, about a year)
     made of real past sessions drawn at random (seed 19), each with these rules. It counts
     how many reach the target, how many hit the max loss, and how many do neither.
Costs are Zerodha intraday charges, worked out at each trade's real size.

The odds are from a short history of one rule. They are not a forecast and not a promise.
"""

import argparse
import datetime
import json
import math
import os
import random
import statistics
import sys

if hasattr(sys.stdout, "reconfigure"):  # the rupee sign on a Windows console
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

COSTS = {"brokerage_pct": 0.03, "brokerage_cap": 20.0, "stt_sell_pct": 0.025, "txn_pct": 0.00297,
         "sebi_per_crore": 10.0, "gst_pct": 18.0, "stamp_buy_pct": 0.003}
NOTE = ("These odds come from about 60 sessions of one rule on free data, without news. They describe "
        "that past; they are not a forecast. Not financial advice.")


def _core():
    """The shared india_quant core: installed, or the repository this skill sits in; None otherwise."""
    for attempt in (0, 1):
        try:
            import india_quant.costs  # noqa: F401
            import india_quant
            return india_quant
        except ImportError:
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if attempt or not os.path.isfile(os.path.join(root, "india_quant", "__init__.py")):
                return None
            sys.path.insert(0, root)
    return None


def _core_costs():
    if _core() is None:
        return None
    try:
        from india_quant import costs as _c
        _c.schedule()
        return _c
    except Exception as e:  # noqa: BLE001
        print("note: india_quant cost schedule unreadable (%s); using embedded flat rates" % e, file=sys.stderr)
        return None


CORE_COSTS = _core_costs()
COST_SOURCE = "india_quant dated schedule" if CORE_COSTS else "embedded flat rates (Nov 2026 cash; no dates)"


class GoalError(Exception):
    pass


def order_costs(value, side, c=COSTS):
    brokerage = min(c["brokerage_cap"], value * c["brokerage_pct"] / 100)
    txn = value * c["txn_pct"] / 100
    sebi = value * c["sebi_per_crore"] / 1e7
    gst = (brokerage + txn + sebi) * c["gst_pct"] / 100
    stt = value * c["stt_sell_pct"] / 100 if side == "sell" else 0.0
    stamp = value * c["stamp_buy_pct"] / 100 if side == "buy" else 0.0
    return brokerage + txn + sebi + gst + stt + stamp


def money(x):
    return ("-" if x < 0 else "") + "₹{:,.0f}".format(abs(x))


# ---------------------------------------------------------------- the goal's rules

class Goal(object):
    def __init__(self, capital, target, max_loss, leverage=1.0, losers=4, per_day=1, risk=None, costs=COSTS):
        if capital <= 0 or target <= 0 or max_loss <= 0:
            raise GoalError("capital, target and max loss must all be above 0")
        if max_loss >= capital:
            raise GoalError("a max loss of %s is the whole %s account: pick less" % (money(max_loss), money(capital)))
        self.capital, self.target, self.max_loss = float(capital), float(target), float(max_loss)
        self.leverage, self.losers, self.per_day = float(leverage), int(losers), int(per_day)
        self.risk = float(risk) if risk else self.max_loss / self.losers
        self.costs = costs

    def size(self, equity, entry, risk_ps):
        """Whole shares for a trade, from the account's equity now; 0 if none fit."""
        room = equity - (self.capital - self.max_loss)          # loss still allowed
        budget = min(self.risk, room)
        if budget <= 0 or risk_ps <= 0:
            return 0
        return max(0, min(int(budget // risk_ps), int(equity * self.leverage // entry)))

    def pnl(self, t, shares):
        gross = (t["exit"] - t["entry"]) * shares
        if CORE_COSTS is not None and self.costs is COSTS and t.get("date"):
            d = datetime.date.fromisoformat(str(t["date"])[:10])
            cost = CORE_COSTS.round_trip("cash_intraday", d, t["entry"] * shares, t["exit"] * shares)[0]
        else:
            cost = order_costs(t["entry"] * shares, "buy", self.costs) + order_costs(t["exit"] * shares, "sell",
                                                                                  self.costs)
        return gross, cost

    def run_days(self, days, record=False):
        """days = [[signals of one session], ...] -> outcome dict for one account."""
        eq, n, path, taken = self.capital, 0, [], []
        for i, sigs in enumerate(days):
            done = 0
            for t in sigs:
                if done >= self.per_day:
                    break
                sh = self.size(eq, t["entry"], t["risk"])
                if sh <= 0:
                    continue
                gross, cost = self.pnl(t, sh)
                eq += gross - cost
                n += 1
                done += 1
                if record:
                    taken.append(dict(date=t["date"], symbol=t["symbol"], shares=sh, entry=t["entry"],
                                      exit=t["exit"], why=t["exit_why"], gross=round(gross, 2),
                                      costs=round(cost, 2), equity=round(eq, 2)))
                if eq >= self.capital + self.target:
                    return {"outcome": "target", "sessions": i + 1, "trades": n, "equity": eq, "taken": taken}
                if eq <= self.capital - self.max_loss + 1e-9:
                    return {"outcome": "max loss", "sessions": i + 1, "trades": n, "equity": eq, "taken": taken}
            path.append(eq)
        return {"outcome": "neither", "sessions": len(days), "trades": n, "equity": eq, "taken": taken}


# ---------------------------------------------------------------- data from trader-backtest

def load_signals(path):
    if not os.path.isfile(path):
        raise GoalError("no %s: run trader-backtest first (backtest.py run --all-signals)" % path)
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    trades = doc.get("trades") or []
    if not trades:
        raise GoalError("%s has no trades" % path)
    warn = None
    if not (doc.get("settings") or {}).get("all_signals"):
        warn = ("%s was run with portfolio limits, so some signals are missing; for the goal, run "
                "backtest.py run --all-signals" % path)
    by_day = {}
    for t in trades:
        by_day.setdefault(t["date"], []).append(t)
    days = [sorted(v, key=lambda t: (t["entry_bar"], t["symbol"])) for _, v in sorted(by_day.items())]
    return doc, days, warn


def typical(days):
    sig = [t for d in days for t in d]
    risk_pct = statistics.median(t["risk"] / t["entry"] * 100 for t in sig)
    return {"signals": len(sig), "sessions": len(days), "median_risk_pct": risk_pct,
            "median_price": statistics.median(t["entry"] for t in sig),
            "avg_r_gross": sum((t["exit"] - t["entry"]) / t["risk"] for t in sig) / len(sig)}


# ---------------------------------------------------------------- commands

def cmd_plan(a):
    g = Goal(a.capital, a.target, a.max_loss, a.leverage, a.losers, a.per_day, a.risk)
    out = ["Goal: %s account, aim %s more (%s total, +%.0f%%), stop for good at %s down (%s left)."
           % (money(g.capital), money(g.target), money(g.capital + g.target), g.target / g.capital * 100,
              money(g.max_loss), money(g.capital - g.max_loss))]
    out.append("Rules: risk %s a trade (max loss / %d: %d losing trades in a row cannot end it), "
               "%d trade a day, flat by 15:15, shares never worth more than %s (x%g)."
               % (money(g.risk), g.losers, g.losers, g.per_day, money(g.capital * g.leverage), g.leverage))
    out.append("At that risk the target is %.1f times the risk a trade: about %d winning trades at 2R with no losers."
               % (g.target / g.risk, math.ceil(g.target / (2 * g.risk))))
    try:
        doc, days, warn = load_signals(a.signals)
    except GoalError as e:
        out.append("(%s; the reality check below needs it.)" % e)
        print("\n".join(out))
        return 0
    ty = typical(days)
    exposure = g.capital * g.leverage
    real_risk = min(g.risk, exposure * ty["median_risk_pct"] / 100)
    cost = order_costs(exposure, "buy") + order_costs(exposure, "sell")
    out += ["",
            "Reality check from %d real signals in trader/backtest.json (%d sessions):" % (ty["signals"], ty["sessions"]),
            "  A typical stop is %.2f%% below the entry. With %s of shares, a trade can only risk about %s, not %s."
            % (ty["median_risk_pct"], money(exposure), money(real_risk), money(g.risk)),
            "  So the target is about %.0f times the real risk a trade (%d+ winning trades at 2R)."
            % (g.target / real_risk, math.ceil(g.target / (2 * real_risk))),
            "  Costs on a full-size round trip: about %s, %.2fR of that risk, win or lose."
            % (money(cost), cost / real_risk if real_risk else float("inf")),
            "  Signals that cost more than %s a share cannot be bought at all." % money(exposure),
            "  The rule's average before costs in this history: %+.3fR a trade." % ty["avg_r_gross"]]
    if warn:
        out.append("note: " + warn)
    if g.leverage > 1:
        out.append("Leverage %gx is intraday margin (MIS): borrowed money. It multiplies losses as fast as "
                   "gains, and the broker squares off near 3:20 PM." % g.leverage)
    out.append("Run goal.py backtest with the same numbers for the odds.")
    print("\n".join(out))
    return 0


def cmd_backtest(a):
    g = Goal(a.capital, a.target, a.max_loss, a.leverage, a.losers, a.per_day, a.risk)
    doc, days, warn = load_signals(a.signals)
    replay = g.run_days(days, record=True)
    rng = random.Random(a.seed)
    counts, sess_to_target, trades_n, ends = {"target": 0, "max loss": 0, "neither": 0}, [], [], []
    for _ in range(a.paths):
        r = g.run_days([days[rng.randrange(len(days))] for _ in range(a.days)])
        counts[r["outcome"]] += 1
        trades_n.append(r["trades"])
        ends.append(r["equity"])
        if r["outcome"] == "target":
            sess_to_target.append(r["sessions"])
    p = {k: round(v / a.paths * 100, 1) for k, v in counts.items()}
    res = {"goal": {"capital": g.capital, "target": g.target, "max_loss": g.max_loss, "leverage": g.leverage,
                    "risk_per_trade": g.risk, "per_day": g.per_day},
           "history": {"sessions": len(days), "first": days[0][0]["date"], "last": days[-1][0]["date"]},
           "replay": {k: v for k, v in replay.items() if k != "taken"},
           "replay_trades": replay["taken"],
           "futures": {"paths": a.paths, "sessions": a.days, "seed": a.seed, "pct": p,
                       "median_sessions_to_target": statistics.median(sess_to_target) if sess_to_target else None,
                       "median_trades": statistics.median(trades_n),
                       "median_end_equity": round(statistics.median(ends), 2)},
           "warning": warn, "note": NOTE, "cost_source": COST_SOURCE}
    if a.json:
        print(json.dumps(res, indent=2, default=str))
        return 0
    rp, f = res["replay"], res["futures"]
    out = ["Goal backtest: %s account, target +%s, max loss %s, risk %s a trade, %d trade a day, leverage %gx."
           % (money(g.capital), money(g.target), money(g.max_loss), money(g.risk), g.per_day, g.leverage),
           "Signals: the opening-range breakout on %s (trader/backtest.json), %d sessions %s to %s."
           % ("%d symbols" % len(doc["settings"]["symbols"]), len(days), res["history"]["first"],
              res["history"]["last"]),
           "",
           "1. Replay, day by day in order: %s after %d sessions and %d trades; account %s (%s)."
           % (rp["outcome"].upper(), rp["sessions"], rp["trades"], money(rp["equity"]),
              money(rp["equity"] - g.capital))]
    if replay["taken"]:
        gross = sum(t["gross"] for t in replay["taken"])
        cost = sum(t["costs"] for t in replay["taken"])
        out.append("   P&L before costs %s, costs %s." % (money(gross), money(cost)))
    out += ["2. %s accounts, each %d sessions drawn from that history (seed %d):"
            % ("{:,}".format(a.paths), a.days, a.seed),
            "     reach the target   %5.1f %%" % p["target"],
            "     hit the max loss   %5.1f %%" % p["max loss"],
            "     neither            %5.1f %%   (still trading after %d sessions)" % (p["neither"], a.days),
            "   Median account at the end: %s; median %s trades."
            % (money(f["median_end_equity"]), int(f["median_trades"]))]
    if f["median_sessions_to_target"]:
        out.append("   The accounts that made it took a median of %d sessions." % f["median_sessions_to_target"])
    if warn:
        out.append("note: " + warn)
    out += ["", NOTE]
    print("\n".join(out))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Turn a money goal into rules and backtest it (trader-goal).")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("plan", "backtest"):
        p = sub.add_parser(name)
        p.add_argument("--capital", type=float, required=True, help="rupees in the account")
        p.add_argument("--target", type=float, required=True, help="rupees of profit you aim for")
        p.add_argument("--max-loss", type=float, required=True, help="rupees you can bear to lose, in total")
        p.add_argument("--leverage", type=float, default=1.0, help="MIS exposure multiple (1 = cash only)")
        p.add_argument("--losers", type=int, default=4, help="losing trades in a row the account must survive")
        p.add_argument("--risk", type=float, help="rupees to risk a trade (default max-loss / losers)")
        p.add_argument("--per-day", type=int, default=1, help="trades a day (1)")
        p.add_argument("--signals", default="trader/backtest.json", help="trader-backtest's output")
        if name == "backtest":
            p.add_argument("--days", type=int, default=250, help="sessions each simulated account lives (250)")
            p.add_argument("--paths", type=int, default=10000)
            p.add_argument("--seed", type=int, default=19)
            p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 1
    try:
        return {"plan": cmd_plan, "backtest": cmd_backtest}[a.cmd](a)
    except GoalError as e:
        print("goal.py: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
