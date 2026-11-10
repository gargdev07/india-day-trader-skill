"""Leg-level audit of options trades: reconciliation, costs, fills and liquidity.

Every options trade carries `legs` (india_quant.options.sim._leg_records): one record per contract position, from order to
exit. This module checks that the legs account for the whole trade, and measures their liquidity.

- reconcile(trades): every expected leg exists, quantities ordered, filled and exited agree, nothing is left open (an
  unclosed short leg is never a finished spread), the legs' entry and exit values, gross, costs and net sum to the trade's,
  each order's costs equal the independent reference (india_quant.research.cost_check), and the trade's risk is the
  structure's largest loss at expiry recomputed from its legs.
- audit_fills(trades, chain): each leg's entry is that contract's open on the entry session plus slippage, and each exit is
  priced as its rule says (a traded close inside the day's range, a traded open, the worse of close and settlement for a leg
  that did not trade, or intrinsic value when the contract is outside the stored strike band).
- liquidity(trades, min_contracts): report only. Measured on the session BEFORE each order (the decision session), never
  on the order's own session, whose volume is not known when the order is placed. Bid/ask spreads and market depth are not
  measurable: NSE's end-of-day files carry neither.
"""

from ..options import sim as OS
from . import cost_check as K

TOL = 0.011
MAX_SHOWN = 20


class _Problems:
    def __init__(self):
        self.items, self.by = [], {}

    def add(self, t, what, **kw):
        self.by[what] = self.by.get(what, 0) + 1
        self.items.append(dict({"symbol": t.get("symbol"), "entry_date": str(t.get("entry_date")), "problem": what}, **kw))

    def result(self, checked):
        return {"clean": not self.items, "checked": checked, "problems_total": len(self.items), "by_problem": self.by,
                "shown": self.items[:MAX_SHOWN]}


def _sign(leg):
    return 1 if leg["side"] == "BUY" else -1


def _expected_legs(t):
    return [x for x in (t.get("strikes") or "").split(",") if x]


def reconcile(trades):
    P = _Problems()
    for t in trades:
        legs = t.get("legs")
        if not legs:
            P.add(t, "no leg records")
            continue
        if len(legs) != len(_expected_legs(t)):
            P.add(t, "legs missing or extra", expected=len(_expected_legs(t)), found=len(legs))
        for g in legs:
            if g["qty_filled"] < g["qty_ordered"]:
                P.add(t, "partial fill", contract=g["contract"], ordered=g["qty_ordered"], filled=g["qty_filled"])
            if g["qty_exited"] != g["qty_filled"] or g["open_qty"] != 0:
                P.add(t, "unclosed short leg" if g["side"] == "SELL" else "unclosed long leg", contract=g["contract"],
                      filled=g["qty_filled"], exited=g["qty_exited"], open_qty=g["open_qty"])
            if g["lot"] != t["shares"]:
                P.add(t, "leg lot differs from the trade's", contract=g["contract"], lot=g["lot"], trade_lot=t["shares"])
        signed = [(_sign(g) * g["lots"], g) for g in legs]
        if abs(sum(q * g["entry_fill"] for q, g in signed) - t["entry"]) > TOL:
            P.add(t, "legs' entry value differs from the trade's")
        if abs(sum(q * g["exit_fill"] for q, g in signed) - t["exit"]) > TOL:
            P.add(t, "legs' exit value differs from the trade's")
        if abs(sum(g["gross"] for g in legs) - t["gross"]) > TOL * len(legs):
            P.add(t, "legs' gross differs from the trade's", legs=round(sum(g["gross"] for g in legs), 4), trade=t["gross"])
        leg_costs = sum(g["costs"] for g in legs)
        if abs(leg_costs - t["costs"]) > TOL * len(legs):
            P.add(t, "legs' costs differ from the trade's (omitted or counted twice)", legs=round(leg_costs, 4), trade=t["costs"])
        if abs(sum(g["net"] for g in legs) - t["net"]) > TOL * len(legs):
            P.add(t, "legs' net differs from the trade's")
        ref = 0.0
        for g in legs:
            units = g["qty_filled"]
            side_in, side_out = ("buy", "sell") if g["side"] == "BUY" else ("sell", "buy")
            r_in = K.reference_order("options", _d(g["entry_date"]), side_in, g["entry_fill"] * units)
            r_out = K.reference_order("options", _d(g["exit_date"]), side_out, g["exit_fill"] * units)
            for label, mine, want in (("entry", g["entry_costs"], r_in), ("exit", g["exit_costs"], r_out)):
                if any(abs(mine.get(c, 0.0) - want[c]) > 1e-4 for c in K.COMPONENTS):
                    P.add(t, "leg costs differ from the reference", contract=g["contract"], order=label)
            ref += sum(r_in.values()) + sum(r_out.values())
        if abs(ref - t["costs"]) > TOL * len(legs):
            P.add(t, "trade costs differ from the reference", reference=round(ref, 4), trade=t["costs"])
        try:
            worst = OS.max_loss([OS.Leg(g["strike"], g["option_type"], _sign(g) * g["lots"]) for g in legs], t["entry"])
        except OS.StructureError:
            P.add(t, "unlimited loss: a short call is not covered")
            continue
        if worst <= 0 or abs(worst - t["risk"]) > max(TOL, 1e-3 * worst):
            P.add(t, "risk differs from the structure's largest loss", recomputed=round(worst, 4), trade=t["risk"])
        if t["risk"] > 0 and abs(t["r_net"] - t["net"] / (t["risk"] * t["shares"])) > 0.00011 + TOL / (t["risk"] * t["shares"]):
            P.add(t, "net R wrong")
    return P.result(len(trades))


def _d(s):
    import datetime as _dt
    return s if isinstance(s, _dt.date) else _dt.date.fromisoformat(str(s))


def audit_fills(trades, chain, slip_bps):
    P = _Problems()
    for t in trades:
        sym = t["symbol"]
        for g in t.get("legs") or []:
            s = _sign(g)
            q = chain.quote(sym, _d(g["entry_date"]), _d(g["expiry"]), g["strike"], g["option_type"])
            if q is None or q.contracts < 1:
                P.add(t, "entry on a session the contract did not trade", contract=g["contract"])
            elif abs(g["entry_price"] - q.open) > 1e-9:
                P.add(t, "entry is not the contract's open", contract=g["contract"], price=g["entry_price"], open=q.open)
            if abs(g["entry_fill"] - OS.slipped(g["entry_price"], s, slip_bps)) > 1e-9:
                P.add(t, "entry slippage wrong", contract=g["contract"])
            qx = chain.quote(sym, _d(g["exit_date"]), _d(g["expiry"]), g["strike"], g["option_type"])
            how, px = g["exit_priced_by"], g["exit_price"]
            if how == OS.CLOSE_TRADED:
                ok = qx is not None and qx.contracts >= 1 and abs(px - qx.close) < 1e-9
            elif how == OS.OPEN_TRADED:
                ok = qx is not None and qx.contracts >= 1 and abs(px - qx.open) < 1e-9
            elif how == OS.STALE:
                ok = qx is not None and abs(px - (min(qx.close, qx.settle) if s > 0 else max(qx.close, qx.settle))) < 1e-9
            elif how == OS.INTRINSIC:
                ok = qx is None and px >= 0
            elif how == OS.DELAYED:
                ok = qx is not None and qx.contracts >= 1 and abs(px - qx.close) < 1e-9
            elif how == OS.SETTLED:
                ok = px >= 0 and str(g["exit_date"]) >= str(g.get("expiry_at_exit") or g["expiry"])[:10]
            else:
                ok = False
            if not ok:
                P.add(t, "exit price breaks its rule", contract=g["contract"], priced_by=how)
            if how in (OS.CLOSE_TRADED, OS.OPEN_TRADED) and qx is not None and not (qx.low - 1e-9 <= px <= qx.high + 1e-9):
                P.add(t, "exit outside the contract's range", contract=g["contract"])
            bps = g.get("exit_slippage_bps", slip_bps)
            if how == OS.SETTLED:
                want = px
            else:
                want = OS.slipped(px, -s, bps) if px > 0 else (0.0 if s > 0 else OS.MIN_FILL)
            if abs(g["exit_fill"] - want) > 1e-9:
                P.add(t, "exit slippage wrong", contract=g["contract"])
    return P.result(len(trades))


def liquidity(trades, min_contracts=None, participation_pct=1.0):
    """Report only; changes no verdict. Per order, against the decision session's contracts traded:
    illiquid (fewer than min_contracts, the strategy's own threshold, or none at all), participation over participation_pct %
    (the research fill gate's cash threshold, proposed, not adopted, for options), and unfillable (more lots than the decision
    session traded). Spreads and depth: not measurable."""
    orders, flags = 0, {}
    shown = []
    for t in trades:
        for g in t.get("legs") or []:
            for side, n in (("entry", g["entry_decision_contracts"]), ("exit", g["exit_decision_contracts"])):
                if n is None:
                    continue                     # a same-session exit has no earlier decision session inside the trade
                orders += 1
                why = []
                if n <= 0:
                    why.append("decision session had no trades")
                elif min_contracts and n < min_contracts:
                    why.append("below the strategy's min_contracts")
                if n > 0 and 100.0 * g["lots"] / n > participation_pct:
                    why.append("participation over %g %%" % participation_pct)
                if g["lots"] > n:
                    why.append("more lots than the decision session traded")
                for w in why:
                    flags[w] = flags.get(w, 0) + 1
                if why and len(shown) < MAX_SHOWN:
                    shown.append({"symbol": t["symbol"], "contract": g["contract"], "order": side, "decision_contracts": n,
                                  "lots": g["lots"], "flags": why})
    return {"orders": orders, "flags": flags, "shown": shown, "spreads": "not measurable: no bid/ask history",
            "depth": "not measurable: no order-book history", "measured_on": "the session before each order"}
