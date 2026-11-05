"""python -m india_quant.paper COMMAND --db PATH

  init --capital N    start a new paper account
  status              cash, positions, orders, kill switch (replayed from the ledger)
  orders              every order and how it ended
  verify              check the ledger's hash chain
  kill --reason R     engage the kill switch
  reset --reason R    release it
  backup --to PATH    copy the ledger

Paper only: nothing here can reach a broker or an exchange.
"""

import argparse
import datetime as dt
import json
import sys

from .. import calendar as cal
from .broker import PaperBroker


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.paper")
    ap.add_argument("cmd", choices=["init", "status", "orders", "verify", "kill", "reset", "backup"])
    ap.add_argument("--db", required=True)
    ap.add_argument("--capital", type=float)
    ap.add_argument("--reason")
    ap.add_argument("--to")
    a = ap.parse_args(argv)
    b = PaperBroker(a.db)
    now = dt.datetime.now(cal.ist())
    if a.cmd == "init":
        if not a.capital:
            ap.error("init needs --capital")
        b.set_capital(a.capital, now)
        print("paper account opened with Rs %.2f" % a.capital)
    elif a.cmd == "status":
        print(json.dumps(b.status(), indent=1, default=str))
    elif a.cmd == "orders":
        for coid, o in b.state.orders.items():
            print(coid, o["instrument"].id, o["side"], o["qty"], o["order_type"], o["status"], "filled", o["filled"])
        for coid, why in b.state.rejected.items():
            print(coid, "REJECTED", "; ".join(why))
    elif a.cmd == "verify":
        print("ledger intact: %d events, schema %d" % (b.ledger.seq, b.ledger.schema_version()))
    elif a.cmd == "kill":
        if not a.reason:
            ap.error("kill needs --reason")
        b.kill(a.reason, now)
        print("kill switch engaged")
    elif a.cmd == "reset":
        if not a.reason:
            ap.error("reset needs --reason")
        b.reset_kill(a.reason, now)
        print("kill switch released")
    elif a.cmd == "backup":
        if not a.to:
            ap.error("backup needs --to")
        print(b.ledger.backup(a.to))
    return 0


sys.exit(main())
