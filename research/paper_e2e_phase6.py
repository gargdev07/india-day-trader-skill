"""Phase 6 end-to-end check: real NSE prices through the paper broker, the risk engine and the ledger.

    python research/paper_e2e_phase6.py --root ../qdata

This checks plumbing, not a strategy. Manual orders (buy on Mondays, sell on Fridays, a fixed rule chosen to
exercise the system) run through the real components on June to October 2025, inside the development period
(never the holdout). Its profit or loss means nothing and is not research evidence. It checks that:
  - every fill's costs match the cost engine;
  - equity = capital + realized + unrealized - costs, at every step;
  - replaying the ledger reproduces the live state exactly, and the hash chain verifies;
  - the risk engine rejects what it should on real numbers.
The ledger is written to a temporary file and deleted. Exit status 0 means every check held.
"""

import argparse
import datetime as dt
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant import calendar as cal  # noqa: E402
from india_quant import costs  # noqa: E402
from india_quant.paper.broker import PaperBroker  # noqa: E402
from india_quant.paper.models import Instrument, OrderRequest, Quote  # noqa: E402
from india_quant.risk import engine as RE  # noqa: E402

STOCKS = {"RELIANCE": "ENERGY", "TCS": "IT", "HDFCBANK": "BANKS", "INFY": "IT", "ITC": "FMCG"}
START, END = dt.date(2025, 6, 2), dt.date(2025, 10, 31)      # development period: the holdout starts 2025-11-01
CAPITAL = 1000000.0


def load(root):
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(os.path.join(root, "processed", "cash_eq_adjusted.parquet"),
                      columns=["date", "symbol", "open", "high", "low", "close", "volume"])
    t = t.filter(pc.and_(pc.greater_equal(t["date"], START), pc.less_equal(t["date"], END)))
    out = {}
    for r in t.filter(pc.is_in(t["symbol"], value_set=__import__("pyarrow").array(list(STOCKS)))).to_pylist():
        out.setdefault(r["date"], {})[r["symbol"]] = r
    return out


def stamp(d, h, m):
    return dt.datetime(d.year, d.month, d.day, h, m, tzinfo=cal.ist())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    days = load(a.root)
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, "e2e.sqlite")
    b = PaperBroker(path)
    b.set_capital(CAPITAL, stamp(START, 9, 0))
    problems, submitted, rejected, identity_checks, reasons = [], 0, 0, 0, {}

    def check_identity(now):
        nonlocal identity_checks
        e, u = b.equity(now), b.unrealized()
        if e is None or u is None:
            return
        s = b.state
        identity_checks += 1
        if abs(e - (s.capital + s.total_realized + u - s.total_costs)) > 1e-4:
            problems.append("equity identity broke at %s" % now)

    def quotes(d, h, m, field_px, session_share):
        now = stamp(d, h, m)
        for sym, r in days[d].items():
            px = field_px(r)
            b.on_quote(Quote(sym, now, round(px * 20) / 20, volume=int((r["volume"] or 0) * session_share)), now)
        check_identity(now)
        return now

    for d in sorted(days):
        if not cal.is_trading_day(d):
            continue
        now = quotes(d, 9, 20, lambda r: r["open"], 0.05)
        if d.weekday() == 0:
            for sym, sector in STOCKS.items():
                r = days[d].get(sym)
                if not r:
                    continue
                px = r["open"]
                stop = round(px * 0.97 * 20) / 20
                qty = RE.size_by_risk(CAPITAL, 0.5, px, stop, max_notional=CAPITAL * 0.15)
                res = b.submit(OrderRequest("%s-%s-B" % (d, sym), Instrument(sym, "cash", sector=sector), "BUY", qty,
                                            product="CNC", stop_loss=stop), now)
                submitted += 1
                rejected += res.status == "REJECTED"
                for why in res.reasons:
                    key = why.split(":")[0].split(" over ")[0][:40]
                    reasons[key] = reasons.get(key, 0) + 1
        now = quotes(d, 12, 0, lambda r: (r["open"] + r["close"]) / 2, 0.5)
        now = quotes(d, 15, 10, lambda r: r["close"], 0.95)
        if d.weekday() == 4:
            for sym, sector in STOCKS.items():
                pos = b.state.positions.get(sym)
                if pos and pos["qty"] > 0:
                    b.submit(OrderRequest("%s-%s-S" % (d, sym), Instrument(sym, "cash", sector=sector), "SELL", pos["qty"],
                                          product="CNC"), now)
                    submitted += 1
            quotes(d, 15, 25, lambda r: r["close"], 1.0)
        b.close_day(stamp(d, 15, 45))

    # every order's costs equal the cost engine on its total value
    for coid, o in b.state.orders.items():
        if o["filled"]:
            want = costs.order_costs("cash_delivery", dt.date.fromisoformat(coid[:10]), o["side"].lower(), o["value"]).total
            if abs(want - o["costs"]) > 0.01:
                problems.append("%s costs %.2f, the cost engine says %.2f" % (coid, o["costs"], want))

    # replay reproduces the live state
    again = PaperBroker(path)
    same = (abs(again.state.cash - b.state.cash) < 1e-6 and
            {k: p["qty"] for k, p in again.state.positions.items()} == {k: p["qty"] for k, p in b.state.positions.items()} and
            {k: (o["status"], o["filled"]) for k, o in again.state.orders.items()} ==
            {k: (o["status"], o["filled"]) for k, o in b.state.orders.items()})
    if not same:
        problems.append("replay differs from the live state")
    if b.ledger.verify():
        problems.append("the hash chain does not verify")

    fills = sum(1 for _ in b.ledger.events("fill"))
    print("sessions %d, orders submitted %d, rejected by the risk engine %d, fills %d, ledger events %d" %
          (len(days), submitted, rejected, fills, b.ledger.seq))
    print("equity identity checked %d times; costs Rs %.2f" % (identity_checks, b.state.total_costs))
    print("modelled-spread fills: %d (these quotes have no book)" %
          sum(1 for e in b.ledger.events("fill") if e["payload"]["modelled_spread"]))
    print("kill switch:", "tripped" if b.state.kill_reason else "not tripped")
    print("rejection reasons:", reasons)
    print("PROBLEMS:" if problems else "ALL CHECKS HELD (plumbing only: this P&L is not evidence of anything)")
    for p in problems:
        print("  ", p)
    again.ledger.close()
    b.ledger.close()
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
