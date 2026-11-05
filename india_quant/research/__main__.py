"""python -m india_quant.research COMMAND [STRATEGY] [--root DATA]

  fetch             store the Nifty 500 list (industry labels) and the Nifty 50 history
  lock-protocol     lock config/research/protocol.json (once per protocol version)
  develop ID        development stage (from RESEARCH)
  validate ID       validation stage (from BACKTESTED)
  holdout ID        the single holdout run (from VALIDATION, committed tree only)
  pipeline          every testable strategy: reference runs for the rejected ports, development for
                    the new ones, validation for those that pass; never the holdout
  revise            every tested strategy again, same rules, on corrected data; statuses do not move
  leaderboard       write research/LEADERBOARD.md
  verify            check the experiment registry's hash chain
"""

import argparse
import datetime as dt
import sys

from ..strategy import registry
from . import experiments as X
from . import runner as R


def _show(rec, rep):
    print("%s %s %s: %s -> %s" % (rec["id"], rec["kind"], rec["strategy"], rec.get("verdict"), rep))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.research")
    ap.add_argument("cmd", choices=["fetch", "lock-protocol", "develop", "validate", "holdout", "pipeline", "revise",
                                    "leaderboard", "verify"])
    ap.add_argument("strategy", nargs="?")
    ap.add_argument("--root", default="data")
    ap.add_argument("--asof", type=dt.date.fromisoformat, default=dt.date(2026, 11, 2))
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        from . import data as D
        print(D.fetch_reference(a.root, a.asof))
    elif a.cmd == "lock-protocol":
        print(R.lock_protocol())
    elif a.cmd in ("develop", "validate", "holdout"):
        if not a.strategy:
            ap.error("%s needs a strategy id" % a.cmd)
        fn = {"develop": R.development, "validate": R.validation, "holdout": R.holdout}[a.cmd]
        _show(*fn(a.strategy, a.root))
        R.leaderboard()
    elif a.cmd == "pipeline":
        protocol, _ = R.load_protocol()
        for sid, why in sorted(protocol["not_testable_in_development"].items()):
            if R.not_testable(sid, why):
                print("not testable: %s (%s)" % (sid, why))
        for sid in protocol["reference_only"]:
            key = registry.get(sid).definition.key()
            if not X.find(kind="reference", strategy=key):
                _show(*R.development(sid, a.root, reference=True))
        for sid in (sorted(protocol["grids"]) + sorted(protocol.get("futures", {}).get("grids", {})) +
                    sorted(protocol.get("options", {}).get("grids", {}))):
            if registry.status(sid) == "RESEARCH":
                _show(*R.development(sid, a.root))
            if registry.status(sid) == "BACKTESTED":
                _show(*R.validation(sid, a.root))
        print(R.leaderboard())
    elif a.cmd == "revise":
        R.revise(a.root)
        print(R.leaderboard())
    elif a.cmd == "leaderboard":
        print(R.leaderboard())
    elif a.cmd == "verify":
        probs = X.verify()
        print("\n".join(probs) if probs else "registry intact: %d records" % len(X.read()))
        return 1 if probs else 0
    return 0


sys.exit(main())
