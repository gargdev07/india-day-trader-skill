"""The end-of-session report: every strategy in the execution registry, accounted for.

    python -m india_quant.ops report [--date D]

One row per strategy version (registry.collect): evaluated or not, data availability, evaluation cycles, signals,
hypothetical entries and exits, gate rejections, hypothetical net P&L and costs, the reason for no activity, errors and
data-quality warnings. Shadow results (hypothetical, unapproved strategies) are separate from the ACTUAL paper books
(the main intraday book and the daily engine's paper account), which are reported from their own ledgers. Written to
<ops home>/reports/session-<date>.json and .md. Daily and F&O strategies are evaluated after the 21:30 data run: a report
written at the close says so for each of them, and re-running it after that run fills them in.
"""

import json

from ..data.atomic import publish_text
from . import homes
from . import registry as R
from .supervisor import _json


def build(day, h=None):
    h = h or homes()
    audit = R.collect(day, h)
    main = _json(h["intraday"] / "telemetry.json") or {}
    main_ok = str(main.get("at", ""))[:10] == str(day)
    paper = (main.get("paper") or {}) if main_ok else {}
    sess = _json(h["intraday"] / "reports" / ("session-%s.json" % day)) or {}
    shadow = _json(h["intraday_shadow"] / "telemetry.json") or {}
    sh_ok = str(shadow.get("at", ""))[:10] == str(day)
    daily = _json(h["daily"] / "engine_status.json") or {}
    events = []
    p = h["ops"] / "events.jsonl"
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(ln)
            except ValueError:
                continue
            if str(e.get("at", ""))[:10] == str(day) and e.get("level") != "info":
                events.append(e)
    checks = sess.get("checks")
    return {
        "session": str(day), "generated_at": audit["generated_at"], "is_session": audit["is_session"],
        "totals": audit["totals"],
        "shadow_strategies": audit["strategies"],
        "actual_paper": {
            "intraday_main_book": {
                "ran": main_ok, "orders": paper.get("orders_total"), "fills": paper.get("fills"), "pnl": paper.get("pnl"),
                "rejected_orders": paper.get("rejected_orders"), "activation_rejections": paper.get("activation_rejections"),
                "kill_switch": paper.get("kill_switch"), "reconciliation": paper.get("reconciliation"),
                "note": "no strategy is approved, so the activation gate refuses every entry: zero fills is the correct result"},
            "daily_engine": {"pid": daily.get("pid"), "state": daily.get("state"), "heartbeat_at": daily.get("heartbeat_at"),
                             "stats": daily.get("stats"), "kill_switch": daily.get("kill_switch")}},
        "reconciliation": {"intraday_main_book": paper.get("reconciliation") if main_ok else "book did not run",
                           "intraday_shadow_book": ((shadow.get("paper") or {}).get("reconciliation")) if sh_ok else "book did not run",
                           "intraday_session_verdict": sess.get("verdict"),
                           "intraday_session_checks": checks if isinstance(checks, (dict, list)) else None},
        "missing_evaluations": {r["key"]: r["reason"] for r in audit["strategies"]
                                if not r["evaluated"] and r["venue"] not in ("retired", "research_only")},
        "intraday_evaluation_frequency": {r["key"]: r.get("frequency") for r in audit["strategies"] if r["venue"] == "intraday_shadow"},
        "news_decisions": _news(day, h),
        "code_freeze": _json(h["ops"] / ("code-%s.json" % day)),
        "supervisor_warnings": events[-200:],
        "parity": _parity(day, h),
    }


def _parity(day, h):
    """Fix plan B20: the session's backtest-to-live parity, stored under <ops>/parity, with 20-session rolling figures."""
    from . import parity as PY
    try:
        doc = PY.session(day, {"main": h["intraday"], "shadow": h["intraday_shadow"]}, data_root=h["data"])
        PY.save(h["ops"], doc)
        return {"session": doc, "rolling": PY.rolling(h["ops"], day)}
    except Exception as e:                       # the report is still written; the failure is shown, not hidden
        return {"error": "%s: %s" % (type(e).__name__, e)}


def _news(day, h):
    from . import api as A
    try:
        return A.news_decisions(day, h)
    except Exception as e:
        return [{"error": "%s: %s" % (type(e).__name__, e)}]


def markdown(doc):
    t = doc["totals"]
    L = ["# INDIA QUANT session report: %s" % doc["session"], "",
         "Generated %s. Every figure comes from a ledger, a report or telemetry written by the engine itself." % doc["generated_at"], ""]
    par = doc.get("parity") or {}
    if par.get("error"):
        L += ["## Parity: backtest against the paper books (fix plan B20)", "", "**Parity not computed:** %s" % par["error"], ""]
    elif par:
        from . import parity as PY
        L += PY.text(par["session"], par["rolling"])
    L += [
         "**%d strategy versions: %d evaluated, %d not evaluated, %d retired, %d research only.** Signals %d, hypothetical entries %d, exits %d, hypothetical net P&L Rs %s." % (
             t["strategies"], t["evaluated"], t["not_evaluated"], t.get("retired", 0), t.get("research_only", 0), t["signals"], t["entries"], t["exits"], t["net_pnl"]), ""]
    names = {"daily_shadow": "Daily stock strategies (daily engine shadow book)",
             "forward_tracker": "Futures and options strategies (nightly forward tracker)",
             "intraday_shadow": "Intraday strategies (intraday shadow book, live Kotak feed)"}
    for venue, title in names.items():
        rows = [r for r in doc["shadow_strategies"] if r["venue"] == venue]
        L += ["## SHADOW (hypothetical): %s" % title, "",
              "| Strategy | Status | Evaluated | Cycles | Signals | Entries | Exits | Gate rejections | Net P&L (Rs) | Costs (Rs) | Reason / warnings |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            note = "; ".join(x for x in [r["reason"]] + r["errors"] + r["warnings"] if x) or ""
            L.append("| %s | %s | %s | %s | %d | %d | %d | %d | %s | %s | %s |" % (
                r["key"], r["registry_status"], "yes" if r["evaluated"] else "**NO**",
                "-" if r["evaluation_cycles"] is None else r["evaluation_cycles"], r["signals"], r["entries"], r["exits"],
                r["gate_rejections"], "-" if r["net_pnl"] is None else r["net_pnl"],
                "-" if r["costs"] is None else r["costs"], note.replace("|", "/")[:260]))
        L.append("")
    gone = [r for r in doc["shadow_strategies"] if r["venue"] == "retired"]
    if gone:
        L += ["## Retired (not evaluated; fix plan B12)", ""] + ["* %s: %s" % (r["key"], r["reason"]) for r in gone] + [""]
    L += ["## Intraday evaluation frequency (every 5-minute candle of every eligible instrument)", "",
          "| Strategy | Version | Instruments | Candles produced | Records | Evaluated | Signals | Skipped | Missed by strategy | Feed gaps (of full session) | Skip reasons |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, f in (doc.get("intraday_evaluation_frequency") or {}).items():
        if not f:
            L.append("| %s | - | - | - | - | - | - | - | - | - | no per-candle record for this session |" % key)
            continue
        L.append("| %s | %s | %d | %d | %d | %d | %d | %d | %s | %d of %d | %s |" % (
            key, f["version"], len(f["instruments"]), f["candles_produced"], f["records"], f["evaluated"], f["signals"],
            f["skipped"], ("**%d**" % f["missed_count"]) if f["missed_count"] else "0", f["feed_gap_count"],
            f["expected_full_session"], json.dumps(f["skip_reasons"]).replace("|", "/")[:160]))
    nd = doc.get("news_decisions") or []
    L += ["", "## News decisions (%d)" % len(nd), ""]
    L += ["* %s %s %s: %s %s" % (str(d.get("at", ""))[11:19], d.get("book"), d.get("strategy"),
                                 "ALLOWED" if d.get("approved") else "ENTRY BLOCKED", "; ".join(d.get("reasons") or []))
          for d in nd[:60]] or ["No entry order reached the news layer."]
    L.append("")
    ap = doc["actual_paper"]
    L += ["## ACTUAL paper books", "",
          "* Intraday main book: ran %s; orders %s, fills %s, P&L %s. %s" % (
              ap["intraday_main_book"]["ran"], ap["intraday_main_book"]["orders"], ap["intraday_main_book"]["fills"],
              json.dumps(ap["intraday_main_book"]["pnl"]), ap["intraday_main_book"]["note"]),
          "* Daily engine: pid %s, state %s, last heartbeat %s, kill switch %s." % (
              ap["daily_engine"]["pid"], ap["daily_engine"]["state"], ap["daily_engine"]["heartbeat_at"], ap["daily_engine"]["kill_switch"]),
          "", "## Reconciliation", "", "```", json.dumps(doc["reconciliation"], indent=1, default=str)[:6000], "```", "",
          "## Missing evaluations (%d)" % len(doc["missing_evaluations"]), ""]
    L += ["* %s: %s" % kv for kv in doc["missing_evaluations"].items()] or ["None."]
    cf = doc.get("code_freeze")
    L += ["", "## Code freeze", "", ("No supervised session recorded a freeze check for this date." if not cf else
          "At start: %s. At close: %s. Changed during the session: **%s**." % (
              "frozen code, unchanged" if (cf.get("at_start") or {}).get("clean") else "NOT the frozen code: %s" % json.dumps(cf.get("at_start"))[:300],
              "unchanged" if (cf.get("at_close") or {}).get("clean") else "differs from the freeze", "YES" if cf.get("changed_during_session") else "no"))]
    L += ["", "## Supervisor warnings (%d)" % len(doc["supervisor_warnings"]), ""]
    L += ["* %s %s" % (e["at"][11:19], e["what"]) for e in doc["supervisor_warnings"][-40:]] or ["None."]
    return "\n".join(L) + "\n"


def write(day, h=None):
    h = h or homes()
    doc = build(day, h)
    R.write_audit({"session": doc["session"], "generated_at": doc["generated_at"], "totals": doc["totals"],
                   "strategies": doc["shadow_strategies"]}, h)
    d = h["ops"] / "reports"
    d.mkdir(parents=True, exist_ok=True)
    publish_text(d / ("session-%s.json" % day), json.dumps(doc, indent=1, default=str))
    publish_text(d / ("session-%s.md" % day), markdown(doc))
    return d / ("session-%s.md" % day)
