"""Retrospective replay of three frozen momentum v2 variants on post-holdout data.

    python -m india_quant.research.mom2_forward [--root ../qdata]

Every run replays the whole forward period from the protocol's forward_paper_from (2 Nov 2026) through the newest
session qdata has published: the same rules, simulator, costs and fills as research (research.runner.run). A name still
held is marked at the last close and reported OPEN, not closed. The holdings for the next rebalance are listed. It
writes versioned JSON in research/forward/ and research/MOMENTUM_V2_REPLAY.md. It records nothing in the
experiment registry and changes no status. This is retrospective and cannot establish paper approval.
"""

import argparse
import datetime as _dt
import json
import sys
from pathlib import Path

from ..strategy import registry
from . import data as D
from . import runner as R

FAMILIES = ("mom2_plain", "mom2_high52", "mom2_lowvol")
REPO = Path(__file__).resolve().parents[2]
QDATA = REPO.parent / "qdata"


def run(root=QDATA):
    protocol, _ = R.load_protocol()
    ds = D.load(root, protocol, "forward")
    lo = D.periods(protocol)["forward"][0]
    last = max(b["d"] for bl in ds.bars.values() for b in bl)
    out = {"generated": _dt.datetime.now().isoformat(timespec="seconds"), "forward_from": str(lo), "data_to": str(last),
           "protocol": protocol["version"], "engine_version": R.sim.ENGINE_VERSION,
           "evidence_type": "retrospective_replay", "families": {}}
    for sid in FAMILIES:
        s = registry.get(sid, "1")
        trades = R.run(s, ds, protocol)
        closed = [t for t in trades if t.get("exit_why") != "data ended"]
        open_ = [t for t in trades if t.get("exit_why") == "data ended"]
        r = [t["r_net"] for t in trades if t.get("r_net") is not None]
        out["families"][sid] = {
            "status": registry.status(sid), "trades": len(trades), "closed": len(closed), "open": len(open_),
            "avg_r_net_marked": round(sum(r) / len(r), 4) if r else None,
            "closed_avg_r_net": round(sum(t["r_net"] for t in closed) / len(closed), 4) if closed else None,
            "holdings": sorted(({"symbol": t["symbol"], "since": str(t["entry_date"]), "entry": t["entry"],
                                 "mark": t["exit"], "r_net_marked": t.get("r_net"), "weight": t.get("weight")}
                                for t in open_), key=lambda x: x["symbol"])}
    return out


def render(doc):
    L = ["# Momentum v2: post-holdout historical replay", "",
         "From %s through %s (the newest session in qdata), protocol v%s, each family's frozen base variant (top 15, "
         "equal weight, no regime filter). Generated %s by `python -m india_quant.research.mom2_forward`. "
         "The replay start precedes the 18 November 2026 strategy freeze. This is reconstructed evidence. A holding "
         "is marked at its last close. Nothing here approves a strategy. Prospective evidence requires recording "
         "decisions before execution prices arrive." % (doc["forward_from"], doc["data_to"], doc["protocol"],
                                                         doc["generated"]), "",
         "| family | status | trades | closed | open | avg net R (open marked) | closed avg net R |",
         "| --- | --- | --- | --- | --- | --- | --- |"]
    for sid, f in doc["families"].items():
        L.append("| %s | %s | %d | %d | %d | %s | %s |" % (sid, f["status"], f["trades"], f["closed"], f["open"],
                                                           f["avg_r_net_marked"], f["closed_avg_r_net"]))
    for sid, f in doc["families"].items():
        L += ["", "## %s: holdings now (%d)" % (sid, len(f["holdings"])), "",
              "| symbol | since | entry | last close | net R so far | weight |", "| --- | --- | --- | --- | --- | --- |"]
        for h in f["holdings"]:
            L.append("| %s | %s | %s | %s | %s | %s |" % (h["symbol"], h["since"], h["entry"], h["mark"],
                                                          h["r_net_marked"], h["weight"]))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.research.mom2_forward")
    ap.add_argument("--root", default=str(QDATA))
    a = ap.parse_args(argv)
    doc = run(Path(a.root))
    d = REPO / "research" / "forward"
    d.mkdir(parents=True, exist_ok=True)
    (d / ("mom2_replay_v%s_%s.json" % (doc["engine_version"], doc["data_to"]))).write_text(json.dumps(doc, indent=1, default=str) + "\n", encoding="utf-8",
                                                       newline="\n")
    (REPO / "research" / "MOMENTUM_V2_REPLAY.md").write_text(render(doc), encoding="utf-8", newline="\n")
    print(render(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
