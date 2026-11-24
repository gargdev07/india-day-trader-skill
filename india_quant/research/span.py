"""Exchange margins for F&O structures from NSE Clearing's daily SPAN risk-parameter file (fix plan B15).

Kotak's margin API prices one order at a time, so it cannot give a spread's margin. The exchange's own figure comes
from SPAN: NSE Clearing publishes, every day, a risk array of 16 price / volatility scenarios for every NIFTY and
BANKNIFTY future and option (archives/nsccl/span/nsccl.YYYYMMDD.s.zip, public). A portfolio's SPAN margin is the worst
scenario of the summed arrays (so a hedge offsets its short leg), plus the calendar-spread charge between expiries.
NSE adds an exposure margin on futures (long or short) and short options (2 % of the underlying's notional for index
derivatives).

    python -m india_quant.research.span fetch [--date YYYY-MM-DD]
    python -m india_quant.research.span report [--date YYYY-MM-DD]

`report` prices the F&O tracker's structures (short straddle, short strangle, iron condor, bull put spread, naked short
put, long future) at that day's SPAN prices, beside the paper simulator's estimate (config/paper/execution.json
margin_pct), and writes research/forward/span_<date>.json and research/SPAN_MARGINS.md.

What this is not: a broker's final figure. Brokers add their own buffers, and NSE has extra rules this file does not
carry (the additional 2 % ELM on short options on expiry day, the calendar-spread treatment on expiry week). Those
are listed in the report, not guessed. Market data only: nothing here can place an order.
"""

import argparse
import datetime as _dt
import io
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HOME = REPO.parent / "market_history" / "nse_span"
URL = "https://nsearchives.nseindia.com/archives/nsccl/span/nsccl.%s.s.zip"
UNDERLYINGS = ("NIFTY", "BANKNIFTY")
EXPOSURE_PCT = 2.0             # NSE exposure margin, index derivatives, % of notional (short options and futures)
EXECUTION = REPO / "config" / "paper" / "execution.json"


class SpanError(RuntimeError):
    pass


# ------------------------------------------------------------------ the file

def path_for(day, home=HOME):
    return Path(home) / ("nsccl.%s.s.zip" % day.strftime("%Y%m%d"))


def fetch(day, home=HOME, opener=None, tries=4, pause=60, sleep=None):
    """Download the day's SPAN file once (kept zipped, ~10 MB). Retried: a task that runs as the PC wakes can start
    before the network is back (23 Nov 2026, 23:27). -> its path."""
    import time
    p = path_for(day, home)
    if p.exists() and p.stat().st_size > 0:
        return p
    req = urllib.request.Request(URL % day.strftime("%Y%m%d"), headers={"User-Agent": "Mozilla/5.0"})
    body = None
    for i in range(tries):
        try:
            body = (opener or urllib.request.urlopen)(req, timeout=120).read()
            break
        except Exception as e:                                  # no file yet (holiday, before ~17:00), or offline
            if i == tries - 1:
                raise SpanError("SPAN file for %s not available after %d tries: %s" % (day, tries, e))
            (sleep or time.sleep)(pause)
    if not body.startswith(b"PK"):
        raise SpanError("SPAN file for %s is not a zip" % day)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".part")
    tmp.write_bytes(body)
    tmp.replace(p)
    return p


def _ra(el):
    r = el.find("ra")
    return [float(a.text) for a in r.findall("a")] if r is not None else None


def parse(source, underlyings=UNDERLYINGS):
    """{underlying: {"spot", "fut": {expiry: {"p", "ra"}}, "opt": {(expiry, "C"|"P", strike): {"p", "d", "ra"}},
    "spreads": [(rate, expiry_a, expiry_b)]}} for the wanted underlyings only. `source`: a zip path or bytes of XML."""
    if isinstance(source, (str, Path)):
        z = zipfile.ZipFile(source)
        fh = z.open(z.namelist()[0])
    else:
        fh = io.BytesIO(source)
    want = set(underlyings)
    out = {u: {"spot": None, "fut": {}, "opt": {}, "spreads": []} for u in want}
    for _, el in ET.iterparse(fh, events=("end",)):
        t = el.tag
        if t in ("phyPf", "futPf", "oopPf"):
            code = el.findtext("pfCode")
            if code in want:
                u = out[code]
                if t == "phyPf":
                    u["spot"] = float(el.find("phy").findtext("p"))
                elif t == "futPf":
                    for f in el.findall("fut"):
                        u["fut"][f.findtext("pe")] = {"p": float(f.findtext("p")), "ra": _ra(f)}
                else:
                    for s in el.findall("series"):
                        pe = s.findtext("pe")
                        for o in s.findall("opt"):
                            u["opt"][(pe, o.findtext("o"), float(o.findtext("k")))] = {
                                "p": float(o.findtext("p")), "d": float(o.findtext("d")), "ra": _ra(o)}
            el.clear()
        elif t == "ccDef":
            code = el.findtext("cc")
            if code in want:
                for sp in el.findall("dSpread"):
                    legs = sp.findall("pLeg")
                    rate = sp.find("rate")
                    if len(legs) == 2 and rate is not None:
                        out[code]["spreads"].append((float(rate.findtext("val")), legs[0].findtext("pe"),
                                                     legs[1].findtext("pe")))
            el.clear()
    return out


# ------------------------------------------------------------------ the margin

def margin(legs, span, exposure_pct=EXPOSURE_PCT):
    """legs: [{"underlying", "kind": "FUT"|"C"|"P", "expiry": "YYYYMMDD", "strike", "units"}] with signed units
    (lots x lot size; negative = short). -> {"span", "scan", "spread_charge", "exposure", "total", "premium_net",
    "worst_scenario"}. Scan risk: the largest summed scenario loss (risk arrays are the loss of one long unit)."""
    by = {}
    for g in legs:
        by.setdefault(g["underlying"], []).append(g)
    scan = spread = exposure = prem = 0.0
    worst = {}
    for und, gs in by.items():
        s = span[und]
        tot = [0.0] * 16
        delta = {}
        for g in gs:
            if g["kind"] == "FUT":
                c = s["fut"].get(g["expiry"])
                d = 1.0
            else:
                c = s["opt"].get((g["expiry"], g["kind"], float(g["strike"])))
                d = c["d"] if c else None
            if c is None:
                raise SpanError("%s %s %s %s is not in the SPAN file" % (und, g["kind"], g["expiry"], g.get("strike")))
            for i, a in enumerate(c["ra"]):
                tot[i] += g["units"] * a
            delta[g["expiry"]] = delta.get(g["expiry"], 0.0) + g["units"] * d
            if g["kind"] == "FUT" or g["units"] < 0:            # futures either side; options only when short
                exposure += abs(g["units"]) * s["spot"] * exposure_pct / 100.0
            if g["kind"] != "FUT":
                prem += g["units"] * c["p"]
        i = max(range(16), key=lambda k: tot[k])
        scan += max(0.0, tot[i])
        worst[und] = i + 1
        rem = dict(delta)
        for rate, a, b in s["spreads"]:                         # calendar spreads, in the file's priority order
            da, db = rem.get(a, 0.0), rem.get(b, 0.0)
            if da * db < 0:
                n = min(abs(da), abs(db))
                spread += n * rate
                rem[a] = da - n * (1 if da > 0 else -1)
                rem[b] = db - n * (1 if db > 0 else -1)
    total_span = scan + spread
    return {"scan": round(scan, 2), "spread_charge": round(spread, 2), "span": round(total_span, 2),
            "exposure": round(exposure, 2), "total": round(total_span + exposure, 2), "premium_net": round(prem, 2),
            "worst_scenario": worst}


def simulator_estimate(legs, span, cfg=None):
    """The paper broker's margin for the same legs (india_quant/paper/broker.py _margin_of): futures at margin_pct
    futures; a short option covered by a long of the same type and expiry at (premium + strike width); a naked short
    at (premium + options_short_naked % of the underlying). Long options: nothing."""
    m = (cfg or json.loads(EXECUTION.read_text(encoding="utf-8")))["margin_pct"]
    total = 0.0
    longs = [g for g in legs if g["kind"] != "FUT" and g["units"] > 0]
    for g in legs:
        s = span[g["underlying"]]
        if g["kind"] == "FUT":
            total += abs(g["units"]) * s["fut"][g["expiry"]]["p"] * m["futures"] / 100.0
            continue
        if g["units"] >= 0:
            continue
        p = s["opt"][(g["expiry"], g["kind"], float(g["strike"]))]["p"]
        cover = [abs(x["strike"] - g["strike"]) for x in longs
                 if x["underlying"] == g["underlying"] and x["kind"] == g["kind"] and x["expiry"] == g["expiry"]
                 and x["units"] >= abs(g["units"])]
        if cover:
            total += abs(g["units"]) * (p + min(cover))
        else:
            total += abs(g["units"]) * (p + s["spot"] * m["options_short_naked"] / 100.0)
    return round(total, 2)


# ------------------------------------------------------------------ the tracker's structures

LOTS = {"NIFTY": 65, "BANKNIFTY": 30}
STEP = {"NIFTY": 50.0, "BANKNIFTY": 100.0}


def _near(s, day):
    """The nearest option expiry on or after `day` that has strikes, and the nearest future."""
    exps = sorted({k[0] for k in s["opt"]})
    e = next((x for x in exps if x >= day.strftime("%Y%m%d")), exps[0])
    futs = sorted(s["fut"])
    return e, next((x for x in futs if x >= day.strftime("%Y%m%d")), futs[0])


def structures(span, day, lots=LOTS):
    """The F&O tracker's structure types, one lot, at the money on the nearest expiry (strikes on the exchange grid)."""
    out = []
    for und in UNDERLYINGS:
        s = span.get(und)
        if not s or s["spot"] is None or not s["opt"]:
            continue
        e, f = _near(s, day)
        strikes = sorted({k[2] for k in s["opt"] if k[0] == e})
        atm = min(strikes, key=lambda k: abs(k - s["spot"]))
        w = STEP[und] * 4                                       # wings / strangle offsets: 4 strikes away
        n = lots[und]

        def leg(kind, k, sign, und=und, e=e, n=n):
            return {"underlying": und, "kind": kind, "expiry": e, "strike": k, "units": sign * n}
        out += [
            ("%s long future" % und, [{"underlying": und, "kind": "FUT", "expiry": f, "strike": None, "units": n}]),
            ("%s naked short put" % und, [leg("P", atm, -1)]),
            ("%s short straddle" % und, [leg("C", atm, -1), leg("P", atm, -1)]),
            ("%s short strangle" % und, [leg("C", atm + w, -1), leg("P", atm - w, -1)]),
            ("%s bull put spread" % und, [leg("P", atm, -1), leg("P", atm - w, 1)]),
            ("%s iron condor" % und, [leg("C", atm + w, -1), leg("C", atm + 2 * w, 1),
                                      leg("P", atm - w, -1), leg("P", atm - 2 * w, 1)]),
        ]
    return out


def report(day, home=HOME, repo=REPO, span=None):
    span = span or parse(fetch(day, home))
    rows = []
    for name, legs in structures(span, day):
        try:
            m = margin(legs, span)
        except SpanError as e:
            rows.append({"structure": name, "error": str(e)})
            continue
        sim = simulator_estimate(legs, span)
        rows.append(dict(m, structure=name, legs=legs, simulator=sim,
                         simulator_error_pct=round(100.0 * (sim - m["total"]) / m["total"], 1) if m["total"] else None))
    doc = {"date": str(day), "source": URL % day.strftime("%Y%m%d"), "exposure_pct": EXPOSURE_PCT,
           "spot": {u: span[u]["spot"] for u in span}, "structures": rows,
           "not_included": ["the additional 2 % ELM on short options on expiry day",
                            "broker buffers above the exchange minimum", "intra-day revisions of the SPAN file"]}
    d = Path(repo) / "research" / "forward"
    d.mkdir(parents=True, exist_ok=True)
    (d / ("span_%s.json" % day)).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    (Path(repo) / "research" / "SPAN_MARGINS.md").write_text(render(sorted(d.glob("span_*.json"))), encoding="utf-8",
                                                             newline="\n")
    return doc


def render(files):
    L = ["# Exchange margins from NSE SPAN vs the paper simulator (fix plan B15)", "",
         "Each night `python -m india_quant.research.span report` prices the F&O tracker's structures (one lot, at the "
         "money, nearest expiry) from NSE Clearing's SPAN file: SPAN = worst of 16 scenarios on the summed risk arrays "
         "plus the calendar-spread charge; exposure = %g %% of the underlying's notional on each future and short option. "
         "\"simulator\" is the paper broker's estimate (`config/paper/execution.json` margin_pct). Error = simulator "
         "minus exchange, as a %% of the exchange figure. Not included: the extra 2 %% ELM on short options on expiry "
         "day, broker buffers." % EXPOSURE_PCT, ""]
    for f in reversed(files[-10:]):
        doc = json.loads(Path(f).read_text(encoding="utf-8"))
        L += ["## %s (spot %s)" % (doc["date"], ", ".join("%s %s" % kv for kv in doc["spot"].items())), "",
              "| structure | SPAN | exposure | exchange total | simulator | simulator error |", "| --- | --- | --- | --- | --- | --- |"]
        for r in doc["structures"]:
            if "error" in r:
                L.append("| %s | %s | | | | |" % (r["structure"], r["error"]))
            else:
                L.append("| %s | %s | %s | %s | %s | %s %% |" % (r["structure"], _inr(r["span"]), _inr(r["exposure"]),
                                                               _inr(r["total"]), _inr(r["simulator"]),
                                                               r["simulator_error_pct"]))
        L.append("")
    return "\n".join(L)


def _inr(x):
    return "Rs %s" % format(round(x), ",")


def _last_session(today):
    from .. import calendar as cal
    d = today
    for _ in range(15):
        if cal.session(d) is not None:
            return d
        d -= _dt.timedelta(days=1)
    return today


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.research.span")
    ap.add_argument("cmd", choices=["fetch", "report"])
    ap.add_argument("--date")
    a = ap.parse_args(argv)
    day = _dt.date.fromisoformat(a.date) if a.date else _last_session(_dt.date.today())
    try:
        if a.cmd == "fetch":
            print(fetch(day))
            return 0
        doc = report(day)
    except SpanError as e:
        print("not done: %s" % e)
        return 1
    print(render([REPO / "research" / "forward" / ("span_%s.json" % day)]))
    return 0 if all("error" not in r for r in doc["structures"]) else 1


if __name__ == "__main__":
    sys.exit(main())
