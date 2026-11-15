"""Decode a recorded day from its raw frames and measure the feed: what step 1 has to establish before any candle or
engine uses this data.

  * coverage: every instrument the recorder subscribed (the .meta.json beside each journal) against what actually
    ticked. An instrument with no tick is MISSING; one whose first tick came late, whose last tick came early, or that
    went quiet for more than `gap_flag_seconds` inside 09:15-15:30 is INCOMPLETE. Subscription acknowledgements that
    did not say SUBSCRIBED are listed. `complete` is true only when nothing is missing or incomplete.
  * per instrument: ticks, duplicates, exchange-time regressions, the longest silence inside market hours, prices
  * the feed: connections, reconnects, silent stretches, auth failures, decode problems, journal damage
  * calibration: the unit and epoch of the exchange timestamps (neither Kotak's doc nor its SDK states them). For each
    candidate the lag "receive time - exchange time" is measured over every tick; a candidate is plausible when its
    median lag lies within [-5 s, +300 s]. Candidates: Unix seconds / ms / us / ns, IST wall-clock seconds stored as if
    UTC, and seconds since 1980-01-01 (NSE's own epoch) in UTC and in IST.

Everything is recomputed from the journal (read one entry at a time), so a decoder change re-measures every session.
"""

import datetime as _dt
import json
import statistics
from pathlib import Path

from ... import calendar as cal
from .. import journal as J
from . import protocol as P

UNITS = (("seconds", 1), ("milliseconds", 1_000), ("microseconds", 1_000_000), ("nanoseconds", 1_000_000_000))
# seconds on another clock: name -> what to add to the raw value to get Unix seconds (UTC)
EPOCHS = (("seconds, IST wall clock stored as UTC", -19800), ("seconds since 1980-01-01 UTC", 315532800),
          ("seconds since 1980-01-01 IST", 315513000))
PLAUSIBLE = (-5.0, 300.0)
MARKET = (_dt.time(9, 15), _dt.time(15, 30))
ACK_OK = ("SUBSCRIBED", "SUCCESS", "OK", "")


def _ist(ns):
    return _dt.datetime.fromtimestamp(ns / 1e9, cal.ist())


def _pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))]


class _Pairs:
    """(receive ns, raw exchange time) for every tick, in two packed int64 arrays."""

    def __init__(self):
        from array import array
        self.recv, self.raw = array("q"), array("q")

    def append(self, pair):
        if 0 < pair[1] < 2 ** 63:
            self.recv.append(pair[0])
            self.raw.append(pair[1])

    def __iter__(self):
        return zip(self.recv, self.raw)

    def __len__(self):
        return len(self.recv)


def calibrate(pairs):
    """pairs: [(recv_ns, raw)] with raw > 0. -> {candidate: {median_lag_s, p5_s, p95_s, plausible}, samples, verdict}."""
    out = {}
    plausible = []
    cands = [(name, (lambda raw, s=scale: raw / s)) for name, scale in UNITS]
    cands += [(name, (lambda raw, o=off: raw + o)) for name, off in EPOCHS]
    for name, to_unix in cands:
        lags = [r / 1e9 - to_unix(raw) for r, raw in pairs]
        if not lags:
            continue
        med = statistics.median(lags)
        ok = PLAUSIBLE[0] <= med <= PLAUSIBLE[1]
        out[name] = {"median_lag_s": round(med, 3), "p5_s": round(_pct(lags, 0.05), 3), "p95_s": round(_pct(lags, 0.95), 3),
                     "plausible": ok}
        if ok:
            plausible.append(name)
    out["samples"] = len(pairs)
    out["verdict"] = (plausible[0] if len(plausible) == 1 else
                      "unresolved: no sample" if not pairs else
                      "unresolved: %s" % (" or ".join(plausible) if plausible else "no candidate gives a plausible lag"))
    return out


def expected(home, day):
    """What the recorder runs of this day subscribed: {key: {"symbol", "index": bool}} from the .meta.json files."""
    out = {}
    d = Path(home) / str(day)
    for p in sorted(d.glob("frames-*.meta.json")) if d.exists() else []:
        try:
            meta = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for kind in ("instruments", "indices"):
            for i in meta.get(kind) or []:
                out[i["key"]] = {"symbol": i.get("symbol"), "index": kind == "indices"}
    return out


def report(home, day, now=None, gap_flag_seconds=300.0, outage_tolerance_seconds=60.0):
    if not isinstance(day, _dt.date):
        day = _dt.date.fromisoformat(str(day))
    now = now or _dt.datetime.now(cal.ist())
    start = _dt.datetime.combine(day, MARKET[0], cal.ist())
    close = _dt.datetime.combine(day, MARKET[1], cal.ist())
    end = close if now >= close else max(start, now)            # a report run mid-session judges only what has passed
    start_ns, end_ns = int(start.timestamp() * 1e9), int(end.timestamp() * 1e9)
    files = J.day_files(home, day)
    out = {"day": str(day), "files": [f.name for f in files], "journal_problems": [], "decode_problems": {}, "feed": {},
           "instruments": {}, "calibration": {}}
    status_counts, statuses = {}, []
    sent = 0
    ltt_pairs, lut_pairs = _Pairs(), _Pairs()      # 16 bytes a tick, not two Python objects
    per = {}
    problems = {}
    acks_refused = []
    # the feed's up and down time, across every run of the day: down until the first subscription, and from every
    # disconnect, auth failure, close, end marker, or a run's last entry when it has no end marker, until the next
    # subscription. Ticks the server sent while it was down were never received (it does not replay them).
    runs, outages, connections = [], [], []
    up, down_since, down_cause = False, 0, "recording not started"
    conn = None
    for f in files:
        dividers, symbols = {}, {}
        run = {"file": f.name, "first": None, "last": None, "end": None}
        first_ns = last_ns = None
        for e in J.scan(f, out["journal_problems"]):
            k, t, d = e["k"], e["t"], e["d"]
            first_ns = t if first_ns is None else first_ns
            last_ns = t
            if k == J.STATUS:
                state = d["state"]
                status_counts[state] = status_counts.get(state, 0) + 1
                if state not in ("connecting", "subscribed"):
                    statuses.append({"at": _ist(t).isoformat(timespec="seconds"), "state": state, "detail": d.get("detail", "")})
                if state == "connected":
                    conn = {"at": t, "acked": set(), "subscribed": False}
                    connections.append(conn)
                elif state == "subscribed":
                    if conn is not None:
                        conn["subscribed"] = True
                    if not up:
                        outages.append((down_since, t, down_cause))
                        up = True
                elif state in ("disconnected", "auth_failed", "closed", "recording_end"):
                    if up:
                        up, down_since, down_cause = False, t, "%s: %s" % (state, d.get("detail", ""))
                    if state == "recording_end":
                        run["end"] = {"reason": d.get("reason"), "until_reached": bool(d.get("until_reached")),
                                      "until": d.get("until"), "at": _ist(t).isoformat(timespec="seconds"), "ns": t}
                continue
            if k == J.SENT:
                sent += 1
                continue
            if k == J.TEXT:
                if d.get("type") in ("auth_ok", "auth_connect") and d.get("dividers"):
                    dividers = {int(x): v for x, v in d["dividers"].items()}      # an entry without dividers changes nothing
                elif d.get("type") == "ack":
                    symbols.update(d.get("symbols") or {})
                    desc = str(d.get("description") or "").upper()
                    bad_code = d.get("error_code") not in (None, 0, "0", 200, "200")
                    if desc not in ACK_OK or (bad_code and not desc):
                        acks_refused.append({"at": _ist(t).isoformat(timespec="seconds"), "error_code": d.get("error_code"),
                                             "description": d.get("description"), "symbols": sorted(d.get("symbols") or {})})
                    elif conn is not None:
                        conn["acked"] |= set(d.get("keys") or d.get("symbols") or {})
                continue
            ticks, probs = P.decode_frame(d, dividers, t, symbols)
            for p in probs:
                problems[p] = problems.get(p, 0) + 1
            for tk in ticks:
                if tk.kind not in ("quote", "index"):
                    continue
                key = "%s|%s" % (tk.segment, tk.token)
                s = per.setdefault(key, {"symbol": tk.symbol, "name": None, "ticks": 0, "duplicates": 0, "time_regressions": 0,
                                         "with_book": 0, "first": None, "last": None, "max_gap_s": 0.0, "max_gap_at": None,
                                         "lead_gap_s": None, "tail_gap_s": None, "low": None, "high": None,
                                         "last_price": None, "last_volume": None,
                                         "_prev": None, "_prev_t": None, "_prev_ltt": None})
                s["symbol"] = s["symbol"] or tk.symbol
                s["name"] = s["name"] or tk.extra.get("name")
                s["ticks"] += 1
                sig = (tk.exchange_time_raw, tk.ltp, tk.volume, tk.bid, tk.ask, tk.bid_qty, tk.ask_qty)
                if sig == s["_prev"]:
                    s["duplicates"] += 1
                s["_prev"] = sig
                if tk.exchange_time_raw and s["_prev_ltt"] and tk.exchange_time_raw < s["_prev_ltt"]:
                    s["time_regressions"] += 1
                if tk.exchange_time_raw and tk.exchange_time_raw > 0:
                    s["_prev_ltt"] = tk.exchange_time_raw
                    ltt_pairs.append((t, tk.exchange_time_raw))
                if tk.update_time_raw and tk.update_time_raw > 0:
                    lut_pairs.append((t, tk.update_time_raw))
                if tk.bid is not None and tk.ask is not None:
                    s["with_book"] += 1
                when = _ist(t)
                if start_ns <= t <= end_ns:
                    if s["lead_gap_s"] is None:                 # the first tick inside market hours
                        s["lead_gap_s"] = round((t - start_ns) / 1e9, 3)
                    if s["_prev_t"] is not None:
                        gap = (t - max(s["_prev_t"], start_ns)) / 1e9
                        if gap > s["max_gap_s"] and s["_prev_t"] >= start_ns:
                            s["max_gap_s"], s["max_gap_at"] = round(gap, 3), when.isoformat(timespec="seconds")
                s["_prev_t"] = t
                s["first"] = s["first"] or when.isoformat(timespec="seconds")
                s["last"] = when.isoformat(timespec="seconds")
                if tk.ltp:
                    s["low"] = tk.ltp if s["low"] is None else min(s["low"], tk.ltp)
                    s["high"] = tk.ltp if s["high"] is None else max(s["high"], tk.ltp)
                    s["last_price"] = tk.ltp
                if tk.volume is not None:
                    s["last_volume"] = tk.volume
        if first_ns is not None:
            run["first"], run["last"] = _ist(first_ns).isoformat(timespec="seconds"), _ist(last_ns).isoformat(timespec="seconds")
        if run["end"] is None and up:                      # killed, crashed, slept or lost power while receiving
            up, down_since = False, last_ns
            down_cause = "the run %s ended without an end marker" % f.name
        conn = None                                       # a new run starts its own connections
        runs.append(run)
    if not up:
        outages.append((down_since, None, down_cause))
    # coverage: what was subscribed against what ticked, over the market hours that have passed
    for s in per.values():
        last = s["_prev_t"]
        if end_ns > start_ns:
            if s["lead_gap_s"] is None:                          # never ticked inside market hours
                s["lead_gap_s"] = round((end_ns - start_ns) / 1e9, 3)
                s["tail_gap_s"] = 0.0
            else:
                s["tail_gap_s"] = round(max(0, end_ns - min(max(last, start_ns), end_ns)) / 1e9, 3)
        for k in [k for k in s if k.startswith("_")]:
            del s[k]
    exp = expected(home, day)
    seen_names = {str(v).upper() for s in per.values() for v in (s["symbol"], s["name"]) if v}
    missing = []
    for key, info in sorted(exp.items()):
        token = key.split("|", 1)[1]
        if key in per or (info["index"] and (token.upper() in seen_names or str(info["symbol"] or "").upper() in seen_names)):
            continue
        missing.append({"key": key, "symbol": info["symbol"]})
    incomplete = {}
    for key, s in sorted(per.items()):
        why = []
        if (s["lead_gap_s"] or 0) > gap_flag_seconds:
            why.append("first market-hours tick %.0f s after 09:15" % s["lead_gap_s"])
        if (s["tail_gap_s"] or 0) > gap_flag_seconds:
            why.append("last tick %.0f s before %s" % (s["tail_gap_s"], end.strftime("%H:%M")))
        if s["max_gap_s"] > gap_flag_seconds:
            why.append("silent for %.0f s until %s" % (s["max_gap_s"], s["max_gap_at"]))
        if why:
            incomplete[s["symbol"] or key] = why
    # feed down time inside the market window
    down = []
    for a, b, cause in outages:
        lo, hi = max(a, start_ns), min(b if b is not None else end_ns, end_ns)
        if hi > lo:
            down.append({"from": _ist(lo).isoformat(timespec="seconds"), "to": _ist(hi).isoformat(timespec="seconds"),
                         "seconds": round((hi - lo) / 1e9, 3), "cause": cause, "open_ended": b is None})
    # every connection that subscribed must have had every requested subscription acknowledged
    unacked = []
    for c in connections:
        if c["subscribed"] and exp:
            left = sorted(set(exp) - c["acked"])
            if left:
                unacked.append({"connection_at": _ist(c["at"]).isoformat(timespec="seconds"), "not_acknowledged": left})
    # completion: established only when every condition holds; each failed one is a reason, printed
    why_not = []
    if not exp:
        why_not.append("no subscription list (.meta.json): what was requested is unknown")
    if not files:
        why_not.append("no journal for this day")
    if now < close:
        why_not.append("the session is not over: the report was run at %s" % now.strftime("%H:%M"))
    for r_ in runs:
        if r_["end"] is None:
            why_not.append("run %s ended without an end marker (last entry %s): killed, crashed, slept or lost power" % (
                r_["file"], r_["last"]))
    last_end = runs[-1]["end"] if runs else None
    if runs and last_end is not None:
        if not last_end["until_reached"]:
            why_not.append("the last run stopped at %s (%s) before its requested stop time %s" % (
                last_end["at"][11:19], last_end["reason"], (last_end["until"] or "none")[11:16]))
        elif last_end["ns"] < int(close.timestamp() * 1e9):
            why_not.append("the requested stop time %s is before the 15:30 close" % (last_end["until"] or "none")[11:16])
    for o in down:
        if o["seconds"] > outage_tolerance_seconds:
            why_not.append("feed down %.0f s from %s to %s (%s)" % (o["seconds"], o["from"][11:19], o["to"][11:19], o["cause"]))
    for u in unacked:
        why_not.append("connection at %s: %d of %d subscriptions never acknowledged (%s)" % (
            u["connection_at"][11:19], len(u["not_acknowledged"]), len(exp), ", ".join(u["not_acknowledged"][:3])))
    if acks_refused:
        why_not.append("%d acknowledgement(s) did not say SUBSCRIBED" % len(acks_refused))
    if missing:
        why_not.append("%d subscribed instrument(s) never ticked" % len(missing))
    if incomplete:
        why_not.append("%d instrument(s) with gaps over %.0f s" % (len(incomplete), gap_flag_seconds))
    if out["journal_problems"]:
        why_not.append("journal damaged: %s" % out["journal_problems"][0])
    out["coverage"] = {"window": [start.isoformat(timespec="minutes"), end.isoformat(timespec="minutes")],
                       "gap_flag_seconds": gap_flag_seconds, "outage_tolerance_seconds": outage_tolerance_seconds,
                       "subscribed": len(exp), "subscription_list_found": bool(exp), "runs": runs, "outages": down,
                       "feed_down_seconds": round(sum(o["seconds"] for o in down), 3),
                       "connections": sum(1 for c in connections if c["subscribed"]), "connections_unacknowledged": unacked,
                       "missing": missing, "incomplete": incomplete, "acks_not_subscribed": acks_refused,
                       "why_not_complete": why_not, "complete": not why_not}
    for r_ in runs:
        if r_["end"]:
            r_["end"].pop("ns", None)
    out["instruments"] = dict(sorted(per.items()))
    out["decode_problems"] = problems
    out["feed"] = {"status_counts": status_counts, "events": statuses, "control_messages_sent": sent,
                   "reconnects": status_counts.get("reconnecting", 0), "auth_failures": status_counts.get("auth_failed", 0),
                   "silent_stretches": status_counts.get("silent", 0), "decode_errors_live": status_counts.get("decode_error", 0)}
    out["calibration"] = {"last_trade_time": calibrate(ltt_pairs), "last_update_time": calibrate(lut_pairs)}
    out["totals"] = {"instruments": len(per), "ticks": sum(s["ticks"] for s in per.values()),
                     "duplicates": sum(s["duplicates"] for s in per.values()),
                     "time_regressions": sum(s["time_regressions"] for s in per.values())}
    return out


def summary_text(r):
    L = ["Kotak feed recording %s: %d file(s), %d instruments, %d ticks (%d duplicates, %d exchange-time regressions)" % (
        r["day"], len(r["files"]), r["totals"]["instruments"], r["totals"]["ticks"], r["totals"]["duplicates"],
        r["totals"]["time_regressions"])]
    c = r["coverage"]
    L.append("COVERAGE %s to %s: %s (%d subscribed, %d missing, %d incomplete, %d acknowledgements not SUBSCRIBED)" % (
        c["window"][0][11:], c["window"][1][11:], "COMPLETE" if c["complete"] else "NOT COMPLETE", c["subscribed"],
        len(c["missing"]), len(c["incomplete"]), len(c["acks_not_subscribed"])))
    if not c["subscription_list_found"]:
        L.append("   no .meta.json beside the journal: what was subscribed is unknown, so coverage cannot be judged")
    for w in c["why_not_complete"]:
        L.append("   NOT COMPLETE because %s" % w)
    for r_ in c["runs"]:
        e = r_["end"]
        L.append("   run %s: %s to %s, %s" % (r_["file"], (r_["first"] or "?")[11:19], (r_["last"] or "?")[11:19],
                                             "ended: %s%s" % (e["reason"], " (stop time reached)" if e["until_reached"] else "")
                                             if e else "NO END MARKER (killed, crashed, slept or lost power)"))
    L.append("   feed down inside the window: %.0f s in %d stretch(es); %d connection(s)" % (
        c["feed_down_seconds"], len(c["outages"]), c["connections"]))
    for o in c["outages"][:20]:
        L.append("      %s to %s  %7.1f s  %s" % (o["from"][11:19], o["to"][11:19], o["seconds"], o["cause"][:80]))
    for m in c["missing"]:
        L.append("   MISSING    %s (%s): subscribed, no tick recorded" % (m["symbol"] or "?", m["key"]))
    for name, why in c["incomplete"].items():
        L.append("   INCOMPLETE %s: %s" % (name, "; ".join(why)))
    for a in c["acks_not_subscribed"][:10]:
        L.append("   ACK        %s error_code %s %s %s" % (a["at"], a["error_code"], a["description"], a["symbols"][:5]))
    f = r["feed"]
    L.append("feed: reconnects %d, auth failures %d, silent stretches %d, control messages %d" % (
        f["reconnects"], f["auth_failures"], f["silent_stretches"], f["control_messages_sent"]))
    for ev in f["events"][:20]:
        L.append("   %s %-12s %s" % (ev["at"], ev["state"], ev["detail"][:100]))
    if r["journal_problems"]:
        L.append("journal problems: %s" % "; ".join(r["journal_problems"][:5]))
    if r["decode_problems"]:
        L.append("decode problems: %s" % r["decode_problems"])
    for name, cal_ in r["calibration"].items():
        L.append("timestamp %s: %s (%d samples)" % (name, cal_["verdict"], cal_["samples"]))
        for cand in [u for u, _ in UNITS] + [e for e, _ in EPOCHS]:
            if cand in cal_:
                L.append("   as %-40s median lag %14s s  (p5 %s, p95 %s)%s" % (
                    cand, cal_[cand]["median_lag_s"], cal_[cand]["p5_s"], cal_[cand]["p95_s"],
                    "  plausible" if cal_[cand]["plausible"] else ""))
    L.append("%-20s %7s %5s %5s %8s %8s %8s %10s %10s" % ("instrument", "ticks", "dups", "book", "lead", "max gap", "tail", "last", "volume"))
    for k, s in r["instruments"].items():
        L.append("%-20s %7d %5d %5d %7.0fs %7.1fs %7.0fs %10s %10s" % (
            (s["symbol"] or k)[:20], s["ticks"], s["duplicates"], s["with_book"], s["lead_gap_s"] or 0, s["max_gap_s"],
            s["tail_gap_s"] or 0, s["last_price"], s["last_volume"]))
    return "\n".join(L)
