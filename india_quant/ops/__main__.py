"""python -m india_quant.ops registry | session | dashboard | report | simulate | status   (see india_quant/ops/__init__.py)"""

import argparse
import datetime as _dt
import json
import logging
import sys

from .. import calendar as cal
from . import homes


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.ops")
    ap.add_argument("cmd", choices=["registry", "session", "dashboard", "report", "simulate", "status", "verify", "freeze",
                                           "parity", "alert-drill", "qualification"])
    ap.add_argument("--date")
    ap.add_argument("--until", help="override the date-effective recorder cutoff (IST HH:MM)")
    ap.add_argument("--symbols")
    ap.add_argument("--top", type=int)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--out")
    ap.add_argument("--no-login-window", action="store_true")
    ap.add_argument("--check", action="store_true", help="freeze: compare the code with the manifest instead of writing it")
    a = ap.parse_args(argv)
    day = _dt.date.fromisoformat(a.date) if a.date else _dt.datetime.now(cal.ist()).date()

    if a.cmd == "qualification":
        from . import REPO, qualification
        result = qualification.refresh(REPO, homes(), day)
        print(json.dumps(result, indent=2))
        return 1 if result['state'] == 'AUDIT ERROR' else 0

    if a.cmd == "registry":
        from . import registry as R
        doc = R.collect(day)
        R.write_audit(doc)
        print("session %s: %s" % (doc["session"], json.dumps(doc["totals"])))
        for r in doc["strategies"]:
            print("  %-30s %-16s %-13s signals %3d  entries %3d  exits %3d  %s" % (
                r["key"], r["venue"], "EVALUATED" if r["evaluated"] else "NOT EVALUATED", r["signals"], r["entries"], r["exits"],
                (r["reason"] or "")[:110]))
        return 0

    if a.cmd == "status":
        from . import supervisor as SV
        s = SV.assess(_dt.datetime.now(cal.ist()), homes())
        print("%s (%s)" % (s["state"], s["phase"]))
        for c in s["checks"]:
            print("  %-4s %-26s %s" % ("ok" if c["ok"] else ("FAIL" if c["critical"] else "warn"), c["name"], c["detail"]))
        return 0 if s["ready"] else 1

    if a.cmd == "session":
        from . import supervisor as SV
        logs = homes()["ops"] / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        fmt = "%(asctime)s %(levelname)s %(message)s"
        logging.basicConfig(level=logging.INFO, format=fmt)
        fh = logging.FileHandler(logs / ("supervisor-%s.log" % _dt.date.today().strftime("%Y%m%d")), encoding="utf-8")
        fh.setFormatter(logging.Formatter(fmt))
        logging.getLogger().addHandler(fh)                 # the console window's output was lost on 17 Nov 2026
        try:
            return SV.Supervisor(until=a.until, symbols=a.symbols or SV.DEFAULT_SYMBOLS, top=a.top,
                                 login_window=not a.no_login_window).run()
        except BaseException:
            logging.getLogger("india_quant.ops").exception("THE SUPERVISOR STOPPED")
            raise

    if a.cmd == "dashboard":
        from . import dashboard as D
        return D.serve(a.port)

    if a.cmd == "report":
        from . import report as RP
        p = RP.write(day)
        print("written: %s" % p)
        return 0

    if a.cmd == "alert-drill":
        from . import alerts as AL
        from . import homes as _homes
        r = AL.drill(_homes()["ops"])
        print(json.dumps(r, indent=1))
        return 0

    if a.cmd == "parity":
        from . import homes as _homes
        from . import parity as PY
        h = _homes()
        doc = PY.session(day, {"main": h["intraday"], "shadow": h["intraday_shadow"]}, data_root=h["data"])
        p = PY.save(h["ops"], doc)
        for line in PY.text(doc, PY.rolling(h["ops"], day)):
            print(line)
        print("written: %s" % p)
        return 0

    if a.cmd == "verify":
        from . import verify as V
        r = V.run(day)
        print(V.text(r))
        return 0 if r["passed"] else 1

    if a.cmd == "freeze":
        from . import freeze as F
        if a.check:
            r = F.check()
            print(F.text(r))
            return 0 if r["clean"] else 1
        print("frozen: %s" % F.write())
        return 0

    if a.cmd == "simulate":
        from . import simulate as SM
        r = SM.run(a.out)
        print(SM.text(r))
        return 0 if r["passed"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
