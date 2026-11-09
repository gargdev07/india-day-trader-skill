#!/usr/bin/env python3
"""Read-only summary of the INDIA QUANT research outputs: strategy lifecycle, tester validation, forward tracker, paper account.

    python3 research.py summary [--data ../qdata]
    python3 research.py strategy lowvol_momentum
    python3 research.py forward [--data ../qdata]

It reads files only (the experiment registry, the status file, the validation results and the daily reports). It never runs
a backtest, changes a status or places an order.
"""

import argparse
import glob
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)


def _records():
    from india_quant.research import experiments as X
    return X.read()


def _status():
    with open(os.path.join(REPO, "research", "strategy_status.json"), encoding="utf-8") as fh:
        return {k: v[-1] for k, v in json.load(fh).items()}


def summary(data):
    st = _status()
    counts = {}
    for v in st.values():
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    print("Strategies by status:", ", ".join("%s %d" % kv for kv in sorted(counts.items())))
    print("Passing every gate (holdout PASS):", sum(1 for r in _records() if r["kind"] == "holdout" and r.get("verdict") == "PASS"))
    print("\nTester validation (synthetic markets with a known truth):")
    for path in sorted(glob.glob(os.path.join(REPO, "research", "tester_validation", "*results.json"))):
        doc = json.load(open(path, encoding="utf-8"))
        crit = doc.get("criteria") or {}
        failed = [k for k, c in crit.items() if not c.get("pass")]
        print("  %-48s %d criteria, %s" % (doc.get("study", os.path.basename(path)), len(crit), "failed: " + ", ".join(failed) if failed else "all met"))
    forward(data, short=True)


def strategy(sid):
    st = _status().get(sid)
    if not st:
        sys.exit("no strategy %s" % sid)
    print("%s: %s (%s, %s)" % (sid, st["status"], st["date"], st["reason"]))
    for r in _records():
        if r["strategy"].split("@")[0] == sid and r["kind"] in ("development", "reference", "revision_development", "validation",
                                                                   "revision_validation", "holdout"):
            m = r.get("metrics") or {}
            failed = [c["name"] for c in r.get("checks") or [] if not c["pass"]]
            print("  %s %-22s %-5s trades=%s avg_net_R=%s %s" % (r["id"], r["kind"], r.get("verdict"), m.get("trades"), m.get("avg_r_net"),
                                                                ("failed: " + ", ".join(failed)) if failed else ""))


def forward(data, short=False):
    reports = sorted(glob.glob(os.path.join(data, "live", "reports", "20*.json")))
    if not reports:
        print("\nNo forward report yet: python -m india_quant.live daily --root %s" % data)
        return
    doc = json.load(open(reports[-1], encoding="utf-8"))
    print("\nForward tracker, %s to %s (evidence only):" % (doc["forward_from"], doc["date"]))
    for key, v in doc["forward"].items():
        sm = v.get("summary") or {}
        print("  %-26s %-9s closed=%s avg_net_R=%s open=%s next=%s" % (
            key, v.get("status"), sm.get("trades"), sm.get("avg_r_net"), ",".join(x["symbol"] for x in v.get("open_positions") or []) or "-",
            ",".join(x["symbol"] for x in v.get("next_session_signals") or []) or "-"))
    p = doc["paper"]
    print("Paper account: equity %s, strategies trading: %s" % (p["status"].get("equity"), ", ".join(p["strategies"]) or "none"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["summary", "strategy", "forward"])
    ap.add_argument("strategy", nargs="?")
    ap.add_argument("--data", default=os.environ.get("INDIA_QUANT_DATA", os.path.join(REPO, "..", "qdata")))
    a = ap.parse_args()
    if a.cmd == "summary":
        summary(a.data)
    elif a.cmd == "strategy":
        strategy(a.strategy or sys.exit("strategy needs an id"))
    else:
        forward(a.data)


if __name__ == "__main__":
    main()
