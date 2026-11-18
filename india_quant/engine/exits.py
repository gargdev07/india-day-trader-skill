"""The exit manager: every open position has a management policy, a resting protective stop, and exits that are sent once.

When an entry fills, the position gets a policy (an engine_exit_policy record), from, in this order:
  1. the entry signal's exit_spec (the test strategy's configured exits; a research strategy's own exit_plan at the signal:
     stop distance, target in R, holding period, and its exit rule evaluated on each completed bar);
  2. the strategy's configured "exits";
  3. the engine's "exits.unowned", ONLY for a position no loaded strategy owns (one the engine did not open itself).
A strategy must state its own exits: the engine refuses at start-up a strategy that has none (check_exits; fix plan B4),
so a strategy's position never falls back to a swing default silently. A position is never left unmanaged: if an owned
position still arrives without a spec (a defect), it gets the unowned policy and an ERROR in the log and the record.

Levels (from the average fill price, on NSE's tick grid): stop (the entry's own stop when it had one), optional target,
trailing percentage, partial exits [{gain_pct, fraction}], and a time limit in sessions or seconds.

On every event of the instrument:
  - the policy follows the broker's position (exit fills reduce it; flat closes the policy and cancels what is left);
  - the high-water mark rises and a trailing stop moves the resting STOP up (never down);
  - due exits are sent in priority: strategy exit, stop breached without a working stop (a gap, or after a restart),
    time, target, partials. A full exit cancels the resting stop first and a partial one shrinks it first, so the
    broker always sees exits that only reduce the position;
  - then the protective stop is made to match the remaining quantity and the current level.

Execution: the stop rests at the paper broker as a STOP order (it becomes a market order when a print reaches it, so a
gap fills at the worse market price, never at the trigger; the fill records the gap). Other exits are market orders. All go
through the OMS and both risk layers: an exit only reduces risk, so exposure limits and the kill switch never block it,
but stale data and an ineligible instrument do.

Idempotency: an exit order's id is derived from (position, condition, attempt), and a condition with an order still
working or already filled is never sent again. A rejected exit is retried under the bounded policy of exits.retry
(retry_allowed): a doubling backoff, at most max_attempts failures, no attempt after max_age_seconds. Then the exit is
EXHAUSTED: the position stays open, flagged unresolved; the kill switch blocks new entries (resting stops and other exits
still work); nothing more is tried for that condition until an operator resets it (retry-exit). Retry state is derived
from the recorded orders, so it survives restarts exactly.

Everything is a ledger record (engine_exit_policy / _update / _order / _alert / _closed), so a restart resumes exactly.
"""

import datetime as _dt
import logging
from decimal import ROUND_CEILING, ROUND_FLOOR

from .. import calendar as cal
from ..strategy.sim import tick_size, to_tick
from . import models as MD
from . import risk as RG
from .oms import instrument_for

log = logging.getLogger("india_quant.engine")


def down(x):
    return to_tick(x, tick_size(x), ROUND_FLOOR)


def up(x):
    return to_tick(x, tick_size(x), ROUND_CEILING)


def check_exits(strategies):
    """Fix plan B4: every loaded strategy states how its positions are managed, either by its class (OWN_EXITS: each
    entry signal carries its exit_spec) or by its configured "exits". Anything else is refused at start-up."""
    from ..config import ConfigError
    bad = sorted(k for k, s in strategies.items()
                 if not getattr(s, "OWN_EXITS", False) and not (getattr(s, "cfg", None) or {}).get("exits"))
    if bad:
        raise ConfigError("no exit rules of its own for %s: configure \"exits\" for it (there is no default for a "
                          "strategy's positions)" % ", ".join(bad))


class ExitManager:
    def __init__(self, engine):
        self.e = engine

    @property
    def cfg(self):
        return self.e.cfg["exits"]

    # ---------------------------------------------------------------- policies

    def _entry_order(self, iid, strategy):
        cands = [o for o in self.e.state.orders.values() if o.role == "entry" and o.side == "BUY" and o.instrument_id == iid
                 and o.filled > 0 and (strategy is None or o.strategy == strategy)]
        return cands[-1] if cands else None

    def _spec(self, entry, strategy):
        if entry is not None:
            sg = self.e.state.signals.get(entry.signal_id) or {}
            if sg.get("exit_spec"):
                return dict(sg["exit_spec"]), "entry signal"
        s = self.e.strategies.get(strategy)
        if s is not None and (s.cfg or {}).get("exits"):
            return dict(s.cfg["exits"]), "strategy configuration"
        if s is not None:
            log.error("position of %s has no exit spec although the strategy states its own exits: unowned policy applied",
                      strategy)
            return dict(self.cfg["unowned"]), "unowned policy: MISSING exit spec (defect)"
        return dict(self.cfg["unowned"]), "unowned policy"

    def adopt(self, now):
        """Give every open position without an active policy one. -> new position ids."""
        out = []
        managed = {m["instrument_id"] for m in self.e.state.active_managed()}
        for iid, pos in self.e.broker.state.open_positions().items():
            if iid in managed:
                continue
            strategy = pos.get("strategy")
            if pos["qty"] < 0:
                self.e.record(now, "engine_exit_policy", position_id="POS-%s-short-%d" % (iid, self.e.broker.ledger.seq),
                              instrument_id=iid, strategy=strategy, qty=pos["qty"], avg=pos["avg"], source="none",
                              stop=None, note="short positions are not managed by this phase: flatten by hand")
                continue
            entry = self._entry_order(iid, strategy)
            spec, source = self._spec(entry, strategy)
            avg = round(pos["avg"], 4)
            stop = entry.stop_loss if entry is not None and entry.stop_loss else None
            if stop is None:
                stop = avg - spec["stop_distance"] if spec.get("stop_distance") else avg * (1 - spec.get("stop_pct", 5.0) / 100.0)
            target = None
            if spec.get("target_distance"):
                target = avg + spec["target_distance"]
            elif spec.get("target_pct"):
                target = avg * (1 + spec["target_pct"] / 100.0)
            partials = [{"price": up(avg * (1 + p["gain_pct"] / 100.0)), "fraction": p["fraction"], "done": False}
                        for p in spec.get("partials") or []]
            pid = "POS-" + (entry.order_id if entry is not None else "%s-%d" % (iid, self.e.broker.ledger.seq))
            if pid in self.e.state.managed:           # the same entry reopened (should not happen): a fresh id
                pid += "-%d" % self.e.broker.ledger.seq
            self.e.record(now, "engine_exit_policy", position_id=pid, instrument_id=iid, strategy=strategy, qty=pos["qty"],
                          avg=avg, source=source, spec=spec, stop=down(stop), initial_stop=down(stop),
                          target=up(target) if target else None, trail_pct=spec.get("trail_pct"), partials=partials,
                          max_hold_sessions=spec.get("max_hold_sessions"), max_hold_seconds=spec.get("max_hold_seconds"),
                          high_water=avg, sessions_held=0, last_session=None, opened_at=now.isoformat(),
                          entry_order=entry.order_id if entry else None, signal_date=spec.get("signal_date"),
                          test=bool(entry.test) if entry else False, product=pos.get("product") or "CNC")
            log.info("position %s managed (%s): stop %s target %s trail %s", pid, source, down(stop), target, spec.get("trail_pct"))
            out.append(pid)
        return out

    # ---------------------------------------------------------------- orders of a position

    def _orders(self, m, condition=None):
        return [o for o in self.e.state.orders.values() if o.position_id == m["position_id"]
                and (condition is None or o.condition == condition)]

    def _working(self, m):
        return [o for o in self._orders(m) if o.state not in MD.TERMINAL]

    def _stop_orders(self, m):
        return [o for o in self._working(m) if o.condition == "stop"]

    def _market_working(self, m):
        return [o for o in self._working(m) if o.condition != "stop"]

    def _send(self, m, condition, qty, ev, now, reason, order_type="MARKET", trigger=None):
        """One exit order for (position, condition), unless one is working or already filled. -> the order or None."""
        order = self._create(m, condition, qty, ev, now, reason, order_type, trigger)
        if order is None:
            return None
        self.e._route(order, ev, now)
        return order

    def _create(self, m, condition, qty, ev, now, reason, order_type="MARKET", trigger=None):
        """The exit order's records (not yet routed), unless one is working, already filled, or the retry policy says no."""
        prior = self._orders(m, condition)
        if any(o.state not in MD.TERMINAL for o in prior):
            return None
        if condition != "stop" and any(o.state == MD.FILLED for o in prior):
            return None
        attempt = len(prior) + 1
        if not self.retry_allowed(m, condition, now, ev):
            return None
        sig = MD.Signal(m["strategy"] or "manual", m["instrument_id"], "SELL", "%s:%s:%d" % (m["position_id"], condition, attempt),
                        ev.ts, reason, qty=qty, order_type=order_type, product=m.get("product") or "CNC", test=m.get("test", False),
                        sector=self.e.sectors.get(m["instrument_id"]), trigger=trigger, role="exit")
        order, new = self.e.oms.create(now, sig, qty, ref_price=ev.price, position_id=m["position_id"], condition=condition)
        if not new:
            return None
        self.e.record(now, "engine_exit_order", position_id=m["position_id"], condition=condition, attempt=attempt,
                      order_id=order.order_id, qty=qty, order_type=order_type, trigger=trigger, reason=reason)
        self.e.stats["orders"] += 1
        return order

    # ---------------------------------------------------------------- bounded retries

    def failures(self, m, condition):
        """Failed attempts of a condition since the last operator reset (derived from the orders: restart-safe)."""
        reset = (m.get("retries") or {}).get(condition, {}).get("reset_at")
        return [o for o in self._orders(m, condition) if o.state in (MD.REJECTED, MD.FAILED) and o.filled == 0
                and (reset is None or o.history[-1]["at"] > reset)]

    @staticmethod
    def classify(reasons):
        text = " ".join(reasons or []).lower()
        for key, cls in (("stale", "stale_data"), ("ledger", "ledger_failure"), ("liquidity", "liquidity"), ("participation", "liquidity"),
                         ("venue", "venue_rejected"), ("exchange", "venue_rejected"), ("after acceptance", "venue_rejected"),
                         ("kill switch", "policy"), ("holiday list", "calendar"), ("session", "market_closed"),
                         ("closed", "market_closed")):
            if key in text:
                return cls
        return "risk_rejected" if text else "unknown"

    def _sessions_since(self, instrument_id, first_day, day):
        """Sessions of the instrument after first_day up to day, counted from its recorded events: weekends, holidays and
        special sessions are whatever NSE actually traded, and the count is the same after a restart."""
        return len({p["ts"][:10] for p in self.e.state.events.values()
                    if p["instrument_id"] == instrument_id and first_day < p["ts"][:10] <= day})

    def retry_allowed(self, m, condition, now, ev=None):
        """The bounded retry policy (exits.retry): at most max_attempts failures, a backoff doubling from base_seconds (capped
        at max_backoff_seconds) between attempts, and no attempt later than max_age_seconds after the first failure. On
        daily bars (ev.kind BAR) time is counted in sessions: one attempt per session, and no attempt later than
        max_age_sessions sessions of the instrument after the first failure. When the budget is spent the exit is
        EXHAUSTED: the position stays open and flagged unresolved, the kill switch blocks new entries, and no further
        attempt is made until an operator resets it (python -m india_quant.engine retry-exit)."""
        pol = self.cfg["retry"]
        fails = self.failures(m, condition)
        state = dict((m.get("retries") or {}).get(condition) or {})
        if state.get("status") == "exhausted":
            return False
        if not fails:
            return True
        first = _dt.datetime.fromisoformat(fails[0].history[-1]["at"])
        last = _dt.datetime.fromisoformat(fails[-1].history[-1]["at"])
        cls = self.classify(fails[-1].reasons)
        wait = min(pol["base_seconds"] * 2 ** (len(fails) - 1), pol["max_backoff_seconds"])
        info = {"attempts_failed": len(fails), "first_failed_at": first.isoformat(), "last_failed_at": last.isoformat(),
                "last_reason": "; ".join(fails[-1].reasons)[:300], "class": cls, "next_at": (last + _dt.timedelta(seconds=wait)).isoformat(),
                "max_attempts": pol["max_attempts"], "reset_at": state.get("reset_at")}
        daily = ev is not None and getattr(ev, "kind", None) == "BAR"
        if daily:
            day = ev.ts.date().isoformat()
            age = self._sessions_since(m["instrument_id"], first.date().isoformat(), day)
            limit = pol.get("max_age_sessions", max(1, int(round(pol["max_age_seconds"] / 86400.0))))
            exhausted = len(fails) >= pol["max_attempts"] or age > limit
            ready = day > last.date().isoformat()
            info.update(next_at="the next session after %s" % last.date().isoformat(), clock="sessions", sessions_since_first=age,
                        max_age_sessions=limit)
        else:
            exhausted = len(fails) >= pol["max_attempts"] or (now - first).total_seconds() > pol["max_age_seconds"]
            ready = now >= last + _dt.timedelta(seconds=wait)
        info["status"] = "exhausted" if exhausted else "retrying"
        if (m.get("retries") or {}).get(condition, {}).get("status") != info["status"] or \
                (m.get("retries") or {}).get(condition, {}).get("attempts_failed") != info["attempts_failed"]:
            retries = dict(m.get("retries") or {})
            retries[condition] = info
            self.e.record(now, "engine_exit_update", position_id=m["position_id"], retries=retries,
                          unresolved_exit=exhausted or bool(m.get("unresolved_exit") and any(
                              v.get("status") == "exhausted" for k, v in retries.items() if k != condition)))
        if exhausted:
            why = "exit %s of %s: %d failed attempts (%s, last: %s): retry budget exhausted" % (
                condition, m["position_id"], len(fails), cls, info["last_reason"])
            self.e.record(now, "engine_exit_alert", position_id=m["position_id"], condition=condition, reason=why, escalation="kill_switch")
            if not self.e.broker.state.kill_reason:
                self.e.kill(why + "; no new risk until an operator resolves it", now)
            log.error(why)
            return False
        return ready

    def reset_retry(self, position_id, reason, now, condition=None):
        """Operator action: a fresh retry budget for an exhausted exit (all conditions when none is named). -> problems."""
        m = self.e.state.managed.get(position_id)
        if m is None or m["status"] != "active":
            return ["no active managed position %s" % position_id]
        if not reason:
            return ["a written reason is needed"]
        retries = dict(m.get("retries") or {})
        for c in ([condition] if condition else list(retries)):
            retries[c] = dict(retries.get(c) or {}, status="reset", reset_at=now.isoformat(), reset_reason=reason)
        self.e.record(now, "engine_exit_update", position_id=position_id, retries=retries, unresolved_exit=False)
        return []

    def _make_room(self, m, qty_out, full, now):
        """Before a market exit: cancel the resting stop (full exit) or shrink it to what will remain (partial)."""
        held = self.e.broker.state.positions[m["instrument_id"]]["qty"]
        for o in self._stop_orders(m):
            left_after = held - qty_out - sum(x.qty - x.filled for x in self._market_working(m))
            if full or left_after <= 0:
                self.e.oms.cancel(now, o, "replaced by a market exit")
            elif o.qty - o.filled != left_after:
                self.e.oms.modify(now, o, qty=o.filled + left_after)

    def _preflight(self, m, qty, ev, now):
        """Would a market exit of qty pass both risk layers once the resting stop has made room for it? -> reasons, empty
        when it would. Nothing is written and no order is touched."""
        e, iid = self.e, m["instrument_id"]
        probe = MD.Order("PREFLIGHT-%s" % m["position_id"], "preflight", m["strategy"] or "manual", iid, "SELL", qty, "MARKET",
                         m.get("product") or "CNC", now.isoformat(), test=m.get("test", False), role="exit")
        last = e.last_event_at.get(iid)
        age = (now - last).total_seconds() if last else None
        reasons = list(RG.check(probe, ev.price, age, e, e.cfg["risk"], e._strategy_cfg(probe.strategy), e._reducing(probe)).reasons)
        reasons += e.broker.exit_problems(e.oms.request(probe, instrument_for(iid, e.sectors.get(iid))), now,
                                          [o.order_id for o in self._stop_orders(m)])
        return reasons

    def _exit(self, m, condition, qty, ev, now, reason, full):
        """A market exit that takes the place of the resting stop (all of it, or part). The transition is:
          1. ask both risk layers whether the exit would be accepted with the stop out of the way (nothing is touched);
          2. refused: the stop stays exactly as it is, and the refusal is recorded as a rejected attempt of the bounded
             retry policy (never a silent loop);
          3. accepted: only now is the stop cancelled (full exit) or shrunk (partial), and the exit sent, in the same
             event: no fill can happen in between, and the two never add up to more than is held (the broker refuses
             a CNC sale that would);
          4. should the exit still not be working afterwards, the stop is restored at once.
        -> the working exit order, or None."""
        if any(o.condition == condition and o.state not in MD.TERMINAL for o in self._orders(m)):
            return None
        if condition != "stop-market" and any(o.condition == condition and o.state == MD.FILLED for o in self._orders(m)):
            return None
        if not self.retry_allowed(m, condition, now, ev):
            return None
        problems = self._preflight(m, qty, ev, now)
        if problems:
            o = self._create(m, condition, qty, ev, now, reason)
            if o is not None:
                self.e.oms.reject(now, o, problems, "exit preflight (the protective stop is left in place)")
            return None
        self._make_room(m, qty, full, now)
        o = self._send(m, condition, qty, ev, now, reason)
        if o is None or o.state in (MD.REJECTED, MD.FAILED, MD.CANCELLED):
            self._ensure_stop(m, ev, now)
            return None
        return o

    def _guard(self, m, now):
        """After managing a position: it has a working protective exit, or that is recorded and flagged (never silent)."""
        m = self.e.state.managed[m["position_id"]]
        held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)
        bare = held > 0 and not self._working(m)
        if bare and not m.get("unprotected"):
            why = "position %s (%d %s) has NO working protective exit: the stop could not be placed and no exit is working" % (
                m["position_id"], held, m["instrument_id"])
            self.e.record(now, "engine_exit_update", position_id=m["position_id"], unprotected=True)
            self.e.record(now, "engine_exit_alert", position_id=m["position_id"], condition="stop", reason=why, escalation="unprotected")
            log.error(why)
        elif not bare and m.get("unprotected"):
            self.e.record(now, "engine_exit_update", position_id=m["position_id"], unprotected=False)

    # ---------------------------------------------------------------- the event

    def on_event(self, ev, now):
        out = {"adopted": self.adopt(now), "actions": []}
        for m in list(self.e.state.active_managed()):
            pos = self.e.broker.state.positions.get(m["instrument_id"])
            held = pos["qty"] if pos else 0
            if m["qty"] <= 0:                         # an unmanaged short: nothing to do here
                continue
            if held <= 0:
                for o in self._working(m):
                    self.e.oms.cancel(now, o, "position closed")
                filled = [o for o in self._orders(m) if o.filled > 0]
                why = filled[-1].condition if filled else "closed outside the exit manager"
                self._record_gaps(m, now)
                self.e.record(now, "engine_exit_closed", position_id=m["position_id"], reason=why)
                out["actions"].append("%s closed (%s)" % (m["position_id"], why))
                continue
            if held != m["qty"]:
                self.e.record(now, "engine_exit_update", position_id=m["position_id"], qty=held)
            if m["instrument_id"] != ev.instrument_id or ev.kind == "CANDLE":   # a candle is a summary, not a price now
                continue
            self._record_gaps(m, now)
            out["actions"] += self._manage(m, held, ev, now)
            self._guard(m, now)
        return out

    def _record_gaps(self, m, now):
        seen = {g["order_id"] for g in m.get("gaps", [])}
        for o in self._orders(m, "stop"):
            if o.filled and o.order_id not in seen and o.trigger and o.avg_price is not None and o.avg_price < o.trigger:
                gaps = list(m.get("gaps", [])) + [{"order_id": o.order_id, "trigger": o.trigger, "fill": o.avg_price,
                                                    "gap": round(o.trigger - o.avg_price, 2)}]
                self.e.record(now, "engine_exit_update", position_id=m["position_id"], gaps=gaps)

    def _manage(self, m, held, ev, now):
        acts = []
        pid = m["position_id"]
        # high-water mark, sessions held, trailing stop
        hw = max(m.get("high_water") or 0.0, ev.price, ev.high or 0.0)
        upd = {}
        if hw > (m.get("high_water") or 0.0):
            upd["high_water"] = hw
        day = ev.ts.date().isoformat()
        if m.get("last_session") != day:
            opened = m["opened_at"][:10]
            upd["last_session"] = day
            upd["sessions_held"] = (m.get("sessions_held") or 0) + (1 if day > opened else 0)
        if m.get("trail_pct"):
            trail = down(hw * (1 - m["trail_pct"] / 100.0))
            if trail > m["stop"]:
                upd["stop"] = trail
                acts.append("%s: trailing stop %s -> %s (high %s)" % (pid, m["stop"], trail, hw))
        if upd:
            self.e.record(now, "engine_exit_update", position_id=pid, **upd)
        # strategy-defined exit rule (research strategies: exit_fn on a completed bar)
        strat = self.e.strategies.get(m["strategy"])
        due = "the strategy's exit rule" if (strat is not None and hasattr(strat, "exit_due") and strat.exit_due(m, ev))             else m.get("strategy_exit_requested")
        if due:
            self._exit(m, "strategy", held, ev, now, due, True) and acts.append("%s: strategy exit" % pid)
            if not self._market_working(m):           # waiting out a backoff, or exhausted: never left without its stop
                acts += self._ensure_stop(m, ev, now)
            return acts
        # the stop breached with no stop resting (a gap through it, or a restart)
        if ev.price <= m["stop"] and not self._stop_orders(m) and not self._market_working(m):
            self._exit(m, "stop-market", held, ev, now, "price %.2f at or below the stop %.2f with no resting stop" % (ev.price, m["stop"]),
                       True) and acts.append("%s: stop breached, market exit" % pid)
            return acts                               # refused: no stop can rest above the price; _guard flags the position
        # time
        due = None
        if m.get("max_hold_sessions") is not None and (m.get("sessions_held") or 0) >= m["max_hold_sessions"]:
            due = "held %d sessions (limit %d)" % (m["sessions_held"], m["max_hold_sessions"])
        if m.get("max_hold_seconds") is not None:
            age = (now - _dt.datetime.fromisoformat(m["opened_at"])).total_seconds()
            if age >= m["max_hold_seconds"]:
                due = "held %.0f s (limit %s s)" % (age, m["max_hold_seconds"])
        if due:
            self._exit(m, "time", held, ev, now, due, True) and acts.append("%s: time exit" % pid)
            if not self._market_working(m):           # refused, or waiting out a retry: never left without its stop
                acts += self._ensure_stop(m, ev, now)
            return acts
        if ev.kind == "BAR":                          # targets and partials are executed inside the bar (bars.py)
            acts += self._ensure_stop(m, ev, now)
            return acts
        # target
        if m.get("target") and ev.price >= m["target"]:
            self._exit(m, "target", held, ev, now, "price %.2f at or above the target %.2f" % (ev.price, m["target"]), True) \
                and acts.append("%s: target exit" % pid)
            return acts
        # partials
        parts = [dict(p) for p in m.get("partials") or []]
        for k, p in enumerate(parts):
            if p["done"] or ev.price < p["price"]:
                continue
            qty = int(m["qty"] * p["fraction"]) if k == 0 else int(held * p["fraction"])
            qty = min(max(qty, 1), held)
            full = qty >= held
            o = self._exit(m, "partial-%d" % (k + 1), qty, ev, now, "price %.2f at or above partial level %.2f: sell %d" % (
                ev.price, p["price"], qty), full)
            if o is not None:
                p["done"] = True
                self.e.record(now, "engine_exit_update", position_id=pid, partials=parts)
                acts.append("%s: partial exit %d of %d" % (pid, qty, held))
            break
        # the protective stop matches what remains and the current level
        acts += self._ensure_stop(m, ev, now)
        return acts

    def _ensure_stop(self, m, ev, now):
        held = self.e.broker.state.positions[m["instrument_id"]]["qty"]
        remaining = held - sum(o.qty - o.filled for o in self._market_working(m))
        stops = self._stop_orders(m)
        stop = self.e.state.managed[m["position_id"]]["stop"]
        if remaining <= 0:
            for o in stops:
                self.e.oms.cancel(now, o, "nothing left to protect")
            return []
        if stops:
            o = stops[0]
            changes = {}
            if o.qty - o.filled != remaining:
                changes["qty"] = o.filled + remaining
            if o.trigger != stop and o.filled == 0:
                changes["trigger"] = stop
            if changes:
                reasons = self.e.oms.modify(now, o, **changes)
                if reasons:
                    self.e.record(now, "engine_exit_alert", position_id=m["position_id"], condition="stop",
                                  reason="stop could not be adjusted: %s" % "; ".join(reasons))
                    return []
                return ["%s: stop adjusted %s" % (m["position_id"], changes)]
            return []
        if ev.price <= stop:
            return []                                 # handled as stop-market above
        o = self._send(m, "stop", remaining, ev, now, "protective stop at %.2f" % stop, order_type="STOP", trigger=stop)
        return ["%s: protective stop %s for %d (%s)" % (m["position_id"], stop, remaining, o.state)] if o else []

    # ---------------------------------------------------------------- daily-bar hooks (bars.py)

    def protect(self, iid, ev, now, price):
        """Adopt new positions of iid and give each its protective stop now (the open of a daily bar)."""
        self.adopt(now)

        class At:
            pass
        shim = At()
        shim.price, shim.ts, shim.instrument_id, shim.kind = price, now, iid, "BAR"
        for m in self.e.state.active_managed(iid):
            self._ensure_stop(m, shim, now)

    def bar_exit(self, m, condition, qty, ev, now, price, note, bars):
        """A target or partial reached inside a daily bar: the exit order is created, routed and filled at the model's price
        from the bar's liquidity budget (bars: the BarExecutor). An order of this condition that an interrupted run of this
        same bar phase left accepted but unfilled is filled now, not sent again."""
        held = self.e.broker.state.positions.get(m["instrument_id"], {}).get("qty", 0)
        stamp = cal.to_ist(now).isoformat()
        o = next((x for x in self._orders(m, condition) if x.state == MD.SUBMITTED and x.filled == 0 and x.created_at == stamp), None)
        if o is None:
            o = self._exit(m, condition, qty, ev, now, note, qty >= held)
        if o is None or o.state != MD.SUBMITTED:
            return None
        payload = bars._fill(o, price, now, note, qty=qty)
        if payload is None:
            return None
        f = {"payload": payload}
        self.e.oms.sync(now)
        if condition.startswith("partial-"):
            parts = [dict(p) for p in self.e.state.managed[m["position_id"]].get("partials") or []]
            parts[int(condition.split("-")[1]) - 1]["done"] = True
            self.e.record(now, "engine_exit_update", position_id=m["position_id"], partials=parts)
        return f["payload"]

    # ---------------------------------------------------------------- strategy exits

    def strategy_exit(self, sig, ev, now):
        """A strategy's SELL signal for a position it holds: one strategy exit per position, sent now."""
        for m in self.e.state.active_managed(sig.instrument_id):
            if m["strategy"] != sig.strategy:
                continue
            self.e.record(now, "engine_exit_update", position_id=m["position_id"], strategy_exit_requested=sig.reason)
            held = self.e.broker.state.positions[m["instrument_id"]]["qty"]
            return self._exit(self.e.state.managed[m["position_id"]], "strategy", held, ev, now, sig.reason, True)
        return None

    # ---------------------------------------------------------------- views

    def view(self):
        out = {}
        for m in self.e.state.active_managed():
            out[m["position_id"]] = {k: m.get(k) for k in ("instrument_id", "strategy", "qty", "avg", "stop", "initial_stop", "target",
                                                           "trail_pct", "high_water", "partials", "max_hold_sessions",
                                                           "max_hold_seconds", "sessions_held", "source", "test", "gaps",
                                                           "unprotected")}
            out[m["position_id"]]["working_exits"] = [{"order_id": o.order_id, "condition": o.condition, "type": o.order_type,
                                                        "trigger": o.trigger, "qty": o.qty, "filled": o.filled, "state": o.state}
                                                       for o in self._working(m)]
            out[m["position_id"]]["protected"] = bool(self._stop_orders(m)) or bool(self._market_working(m))
            out[m["position_id"]]["alerts"] = m.get("alerts", [])
            out[m["position_id"]]["retries"] = m.get("retries") or {}
            out[m["position_id"]]["unresolved_exit"] = bool(m.get("unresolved_exit"))
        return out
