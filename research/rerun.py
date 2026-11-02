"""Re-run every published backtest and save the headline numbers, for before/after comparisons.

    python research/rerun.py --asof 2026-11-01 --out ../_port/baseline.json      (from a folder with trader/cache)
    python research/rerun.py --asof 2026-11-01 --out after.json --compare baseline.json

Runs: the intraday ORB backtest, the daily setups (5-day swing), and the go-live test of
oversold and the three pre-registered strategies. --source nse --data-root DIR runs the
daily ones on NSE's official adjusted data instead of Yahoo.
"""

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BT = os.path.join(HERE, "..", "trader-backtest", "backtest.py")
VALIDATE = ("oversold", "rsi2_trend", "momentum_12_1", "high52_trend")


def run(args):
    out = subprocess.run([sys.executable, BT] + args + ["--json", "--no-write"], capture_output=True, text=True,
                         encoding="utf-8")
    if not out.stdout.strip():
        raise SystemExit("backtest failed: %s\n%s" % (" ".join(args), out.stderr[-800:]))
    return json.loads(out.stdout)


def collect(asof, extra):
    res = {}
    if "--source" not in extra:
        s = run(["run", "--asof", asof, "--quiet"])["summary"]
        res["orb_intraday"] = {k: s.get(k) for k in ("trades", "win_rate", "avg_r_gross", "avg_r_net", "pnl_gross",
                                                     "costs", "pnl_net")}
    g = run(["daily", "--asof", asof, "--quiet"] + extra)["groups"]
    res["daily_swing"] = {k: {"trades": v.get("trades"), "avg_r_gross": v.get("avg_r_gross"),
                              "avg_r_net": v.get("avg_r_net")} for k, v in g.items()}
    for s in VALIDATE:
        v = run(["validate", "--setup", s, "--asof", asof] + extra)
        res["validate_" + s] = {"passed": v["passed"], "checks": [c["ok"] for c in v["checks"]],
                                "numbers": {u: {k: n.get(k) for k in ("trades", "avg_r_net")}
                                            for u, n in v["numbers"].items() if isinstance(n, dict)}}
    return res


def diff(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            out += diff(a.get(k), b.get(k), path + "/" + str(k))
    elif a != b:
        out.append((path, a, b))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--compare")
    ap.add_argument("--source", choices=["yahoo", "nse"], default="yahoo")
    ap.add_argument("--data-root")
    a = ap.parse_args()
    extra = ["--source", "nse", "--data-root", a.data_root] if a.source == "nse" else []
    res = collect(a.asof, extra)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print("wrote", a.out)
    if a.compare:
        with open(a.compare, encoding="utf-8") as fh:
            base = json.load(fh)
        for path, x, y in diff(base, res):
            print("%-60s %s -> %s" % (path, x, y))


if __name__ == "__main__":
    main()
