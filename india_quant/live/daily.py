"""The daily forward run (forward research monitoring on NSE end-of-day data; no orders, no broker):

    python -m india_quant.live daily --root ../qdata               # fetch, process, track forward, report
    python -m india_quant.live daily --root ../qdata --no-fetch    # the same on data already processed
    python -m india_quant.live daily --root ../qdata --refresh-from-cache  # rebuild from imported bhavcopies
    python -m india_quant.live status --root ../qdata

Exit codes: 0 OK; 1 FAILED (a required dataset failed or is incomplete); 2 DEGRADED (optional reference data failed or a
dataset or tracker is stale); 3 another run holds the lock (nothing was touched).

Steps, each recorded in <root>/live/runs/<run id>.json, runs.jsonl and logs/<run id>.log:
  1. nse (required): NSE CM and F&O bhavcopies through today when published (a file is never assumed to exist), validated
     before storing; build; process cash, exit series and the F&O master. The watermark (processed/manifest.json,
     complete_through) advances only when every day up to it is settled and processing succeeded. Processing reads only
     the new or changed validated days (processed/cache/, derived data) and reuses stored Yahoo split answers that
     already cover every split candidate, so a normal night downloads one day, not the history.
  2. futures (required for the futures strategies tracked): processed/futidx.parquet rebuilt from the validated F&O days.
  2b. options (optional): processed/optidx.parquet rebuilt from the validated F&O days (index option chains).
  3. index (required): processed/index_eod.parquet, the Nifty 50 and Nifty Bank closes from NSE's own F&O bhavcopy
     (protocol v19; india_quant.data.index_eod), validated before it is published. The market filter, relative strength
     and the futures basis use them in the forward period. Yahoo is used neither for them nor for their freshness.
  4. reference (optional): the Nifty 500 list (NSE, industry labels). The trading calendar is NSE's own sessions.
  5. track: config/live/forward.json's strategies on the forward period (simulated trades on observed bars: evidence only).
  6. paper: approved strategies only (none is approved: nothing trades).
  7. report: <root>/live/reports/<watermark date>.md / .json and latest.md, with every dataset's own last date.
"""

import argparse
import datetime as _dt
import json
import sys
import time
from functools import partial
from pathlib import Path

from .. import calendar as cal
from .. import config
from ..data.atomic import clean_staging, publish_text
from ..research import runner as R
from ..strategy import registry
from . import forward as FW
from . import runtime as RT

OK, DEGRADED, FAILED, LOCKED = 0, 2, 1, 3
STATUS = {OK: "OK", DEGRADED: "DEGRADED", FAILED: "FAILED", LOCKED: "LOCKED"}


def _today_ist():
    return (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=5, minutes=30)).date()


def joint_reference_session(day):
    """A cash holiday alone must not settle absent F&O reports on a weekday."""
    expected=cal.primary_session(day)
    year=cal._cal()['years'].get(str(day.year),{})
    if expected is False and day.weekday()<5 and 'fo' not in year.get('verified_segments',['cash','fo']):
        return None
    return expected


def _max_date(path, column="date"):
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    if not Path(path).exists():
        return None
    v = pc.max(pq.read_table(path, columns=[column])[column]).as_py()
    return v


def _manifest(root):
    p = Path(root) / "processed" / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def dataset_dates(root):
    """Each dataset's own last date (None if missing). Observed data only; nothing here is simulated."""
    root = Path(root)
    pr = root / "processed"
    out = {"nse_watermark": _manifest(root).get("complete_through"),
           "cash": _max_date(pr / "cash_eq_adjusted.parquet"), "cash_exit_series": _max_date(pr / "cash_exit_series_adjusted.parquet"),
           "futures": _max_date(pr / "futidx.parquet"), "options": _max_date(pr / "optidx.parquet")}
    cov = index_coverage(root)
    for name, index in INDEX_DATASETS:
        out[name] = (cov.get(index) or {}).get("last")
    return {k: (str(v) if v is not None else None) for k, v in out.items()}


INDEX_DATASETS = (("index_nifty50", "NIFTY 50"), ("index_niftybank", "NIFTY BANK"))


def index_coverage(root):
    """{index name: {first, last, sessions, missing}} of processed/index_eod.parquet (NSE), {} when it is missing."""
    from ..data import index_eod
    try:
        return index_eod.coverage(root)
    except Exception:
        return {}


def index_status(root, dates):
    """Per index: its coverage and "current", "stale" (behind the NSE watermark) or "missing"."""
    wm = dates.get("nse_watermark") or dates.get("cash")
    cov = index_coverage(root)
    out = {}
    for name, index in INDEX_DATASETS:
        c = dict(cov.get(index) or {})
        last = c.get("last")
        c["status"] = "missing" if not last else ("stale" if wm and last < wm else "current")
        out[index] = c
    return out


# ---------------------------------------------------------------- default steps

def step_nse(root, today, warnings, *, from_cache=False, quarantine_unresolved=False):
    from ..data import nse
    from ..data import pipeline as P
    from ..data.store import RawStore, STATUS_OK
    store = RawStore(root)
    fetcher = None if from_cache else nse.Fetcher(pause=0.6)
    man = _manifest(root)
    prev = man.get("complete_through") or (str(_max_date(Path(root) / "processed" / "cash_eq_adjusted.parquet") or "") or None)
    start = (_dt.date.fromisoformat(prev) + _dt.timedelta(days=1)) if prev else _dt.date(2019, 7, 1)
    n, failed = 0, {}
    if fetcher is not None:
        n, failed = P.ingest(store, fetcher, start, today, include_today=True, scheduled=joint_reference_session)
        if failed:
            raise nse.NSEDataError("NSE fetch failed; processing skipped: %s" %
                                   "; ".join("%s: %s" % item for item in sorted(failed.items())))
        try:
            P.fetch_symbol_changes(store, fetcher)
        except Exception as e:
            warnings.append("optional: NSE symbol-change list not refreshed (%s); the stored one is used" % e)
    last, problems = P.settled_through(store, start, today, scheduled=joint_reference_session)
    if problems and problems[0]["date"] == today.isoformat():
        statuses = problems[0]["segments"].values()
        if STATUS_OK not in statuses:
            problems = []  # today's report is polled again. Any overdue earlier session still fails.
    if from_cache and problems:
        first = problems[0]
        raise nse.NSEDataError("local NSE reports incomplete for %s: %s" % (first["date"], first["segments"]))
    built = P.build(store, root, start, today)
    proc = P.process_cash(root, store=store, fetcher=fetcher, cached_splits=from_cache,
                          quarantine_unresolved=from_cache and quarantine_unresolved)
    if proc.get("quarantined_symbols"):
        warnings.append("cash symbols excluded pending split verification: %s" % ", ".join(proc["quarantined_symbols"]))
    proc.update(P.process_exit_series(root, store=store))
    proc.update(P.process_fo_master(root))
    past_failed = {k: v for k, v in failed.items() if k.split("/")[1] < today.isoformat()}
    return {"from": str(start), "to": str(today), "files_fetched": n, "fetch_failed": failed, "fetch_failed_past_days": past_failed,
            "build": built, "process": proc, "previous_watermark": prev, "settled_through": str(last) if last else prev,
            "settle_problems": problems}


def step_futures(root, today, warnings):
    from ..futures import series as FS
    rows = FS.extract(root)
    return {"futidx_rows": rows}


def step_options(root, today, warnings):
    """processed/optidx.parquet rebuilt from the validated F&O days (the NIFTY / BANKNIFTY chains the options strategies
    are tracked on). Optional: a failure leaves the previous chain and is a warning."""
    from ..options import chain
    return {"optidx_rows": chain.extract(root, log=lambda *a: None)}


def step_index(root, today, warnings):
    from ..data import index_eod
    return index_eod.build(root)


def step_reference(root, today, warnings):
    return R.D.fetch_reference(root, today, refresh=True, indices=False)      # the Nifty 500 list only, no Yahoo index


def step_track(root, ids, protocol):
    return FW.track(root, ids, protocol)


def step_paper(root, cfg, protocol):
    from ..paper.broker import PaperBroker
    from .bridge import Bridge
    wanted = cfg["paper"]["strategies_from_status"]
    strategies = [strategy for strategy in registry.latest() if strategy.definition.kind in ("per_stock", "cross_sectional")
                  and registry.status_for(strategy.definition) in wanted]
    target_strategies = [s.definition.key() for s in strategies if getattr(s, "HOLD_WHILE_SELECTED", False)]
    strategies = [s for s in strategies if not getattr(s, "HOLD_WHILE_SELECTED", False)]
    folder = Path(root) / "live"
    folder.mkdir(parents=True, exist_ok=True)
    b = PaperBroker(str(folder / "paper.sqlite"))
    if b.state.capital is None:
        start = R.D.periods(protocol)["forward"][0]
        b.set_capital(cfg["paper"]["capital"], _dt.datetime(start.year, start.month, start.day, 8, 0, tzinfo=cal.ist()))
    br = Bridge(b, folder / "plans.json", strategies, registry.execution_status)
    done = []
    if strategies:
        ds = R.dataset("per_stock", root, protocol, "forward")
        lo = R.D.periods(protocol)["forward"][0]
        last = _dt.date.fromisoformat(br.plans["last_session"]) if br.plans["last_session"] else None
        for d in ds.calendar:
            if d >= lo and (last is None or d > last):
                br.session(ds, d)
                done.append(str(d))
    st = b.status()
    out = {"strategies": [s.definition.key() for s in strategies], "sessions_replayed": done,
           "requires_separate_target_book": target_strategies,
           "status": {k: st.get(k) for k in ("capital", "cash", "equity", "realized", "costs", "kill_reason")},
           "open_positions": {k: v["qty"] for k, v in b.state.positions.items() if v["qty"]},
           "ledger_ok": not b.ledger.verify()}
    b.ledger.close()
    return out


DEFAULT_STEPS = {"nse": step_nse, "futures": step_futures, "options": step_options, "index": step_index, "reference": step_reference, "track": step_track,
                 "paper": step_paper}


# ---------------------------------------------------------------- staleness

def staleness(dates, forward, warnings, errors):
    """Compare every dataset and every tracked strategy with the NSE watermark. Stale results are never labelled current."""
    wm = dates.get("nse_watermark") or dates.get("cash")
    if not wm:
        errors.append("required: no NSE watermark and no processed cash data")
        return {}
    for name in ("cash", "futures"):
        if dates.get(name) is None:
            errors.append("required: %s data missing" % name)
        elif dates[name] < wm:
            errors.append("required: %s data ends %s, before the NSE watermark %s" % (name, dates[name], wm))
    for name in ("index_nifty50", "index_niftybank"):                # NSE-derived (protocol v19), each judged on its own
        if dates.get(name) is None:
            errors.append("required: %s (NSE F&O underlying price) missing: no forward entry needing it can be signalled" % name)
        elif dates[name] < wm:
            warnings.append("degraded: %s ends %s, before the NSE watermark %s: the market filter, relative strength and the "
                            "futures basis have no value after it, so no new entry needing it is signalled on those sessions"
                            % (name, dates[name], wm))
    stale = {}
    for key, v in (forward or {}).items():
        if "skipped" in v:
            continue
        if "error" in v:
            errors.append("required: %s could not be tracked: %s" % (key, v["error"]))
            stale[key] = "error"
            continue
        want = dates["futures"] if v["kind"] == "futures" else dates["cash"]
        if v.get("last_session") is None or (want and v["last_session"] < want):
            stale[key] = "processed through %s, data through %s" % (v.get("last_session"), want)
            warnings.append("stale: %s %s" % (key, stale[key]))
    return stale


# ---------------------------------------------------------------- report

def _md(doc):
    st = doc["status"]
    lines = ["# Daily forward report: %s" % st, "",
             "Run %s, generated %s (IST %s). Forward research monitoring on NSE end-of-day data: prices are **observed**; trades, "
             "R and positions are **simulated** by the research engine. No order is placed anywhere; live trading is disabled." % (
                 doc["run_id"], doc["generated_at"], doc["generated_ist"]), "",
             "## Data dates (each dataset's own last session)", "", "| dataset | last date |", "| --- | --- |"]
    for k, v in doc["dates"].items():
        lines.append("| %s | %s |" % (k, v or "**missing**"))
    if doc.get("index_status"):
        lines += ["", "Index closes: NSE F&O bhavcopy underlying price (protocol v19), not Yahoo.", "",
                  "| index | first | last | sessions | missing sessions | status |", "| --- | --- | --- | --- | --- | --- |"]
        for name, v in doc["index_status"].items():
            lines.append("| %s | %s | %s | %s | %s | %s |" % (name, v.get("first"), v.get("last"), v.get("sessions"),
                                                            ", ".join(v.get("missing") or []) or "none", v["status"]))
    if doc["errors"]:
        lines += ["", "## Errors", ""] + ["- %s" % e for e in doc["errors"]]
    if doc["warnings"]:
        lines += ["", "## Warnings", ""] + ["- %s" % w for w in doc["warnings"]]
    if doc.get("forward") is not None:
        lines += ["", "## Forward tracker (evidence only; no status moves)", "",
                  "| strategy | status | last session processed | closed trades | avg net R | sum R | integrity | open now | next-session signals |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for key, v in doc["forward"].items():
            if "skipped" in v or "error" in v:
                lines.append("| %s | %s | %s | | | | | | |" % (key, v.get("status"), v.get("skipped") or "**ERROR** " + v["error"]))
                continue
            sm = v["summary"]
            ok = "clean" if not (v["integrity"]["fills"] or v["integrity"]["costs"]) else json.dumps(v["integrity"])
            last = v.get("last_session")
            if key in doc.get("stale", {}):
                last = "**STALE** %s" % last
            sig = ", ".join(x["symbol"] for x in v["next_session_signals"]) or "none"
            op = v.get("open_positions") or []
            now = ", ".join("%s %+.1f%%" % (x["symbol"], 100 * (x["last_close"] / x["entry"] - 1)) for x in op) or "none"
            lines.append("| %s | %s | %s | %d | %s | %s | %s | %s | %s |" % (key, v["status"], last, sm["trades"], sm.get("avg_r_net", ""),
                                                                           sm.get("sum_r_net", ""), ok, now, sig))
    p = doc.get("paper")
    if p is not None:
        lines += ["", "## Paper ledger", "",
                  "Strategies trading: %s." % (", ".join(p["strategies"]) or "**none**: no strategy is PAPER_APPROVED, so nothing trades "
                                               "and the ledger below is untouched"),
                  "", "```", json.dumps(p["status"], indent=1, default=str), "```"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- the run

def daily(root, do_fetch=True, steps=None, today=None, argv=None, *, refresh_from_cache=False, quarantine_unresolved=False, phase=None):
    """-> (exit code, report document or None)."""
    root = Path(root)
    live = root / "live"
    lock = RT.RunLock(live / "daily.lock")
    try:
        stale_lock = lock.acquire()
    except RT.LockHeld as e:
        print("LOCKED: %s. Nothing was touched." % e)
        return LOCKED, None
    S = dict(DEFAULT_STEPS)
    if refresh_from_cache:
        S["nse"] = partial(step_nse, from_cache=True, quarantine_unresolved=quarantine_unresolved)
    S.update(steps or {})
    t0 = time.time()
    started = _dt.datetime.now(_dt.timezone.utc)
    run_id = RT.new_run_id(started)
    today = today or _today_ist()
    warnings, errors, steps_out, timings = [], [], {}, {}
    if stale_lock:
        warnings.append("a stale lock from a dead run was moved aside: %s" % stale_lock)
    doc = None
    code = OK
    try:
        with RT.captured(live / "logs" / ("%s.log" % run_id)):
            print("run %s start %s today(IST) %s fetch=%s" % (run_id, started.isoformat(), today, do_fetch))
            removed = clean_staging(root / "processed") + clean_staging(root / "raw") + clean_staging(root / "validated")
            if removed:
                warnings.append("removed %d staging file(s) left by an interrupted run" % removed)
            protocol, _ = R.load_protocol()
            cfg = config.load("live/forward.json")
            nse_ok = True
            if do_fetch or refresh_from_cache:
                for name, required in (("nse", True), ("futures", True), ("options", False), ("index", True), ("reference", False)):
                    if refresh_from_cache and name == "reference":
                        continue
                    if name in ("futures", "options", "index") and not nse_ok:
                        continue
                    ts = time.time()
                    try:
                        if phase:
                            phase(name)
                        if name == "nse":
                            from ..ops.reference_repair import import_inbox_locked
                            intake = import_inbox_locked(root, today)
                            if intake is not None:
                                steps_out["reference_inbox"] = intake
                        steps_out[name] = S[name](root, today, warnings)
                        timings[name] = round(time.time() - ts, 1)
                        print("step %s ok (%.0f s)" % (name, timings[name]))
                    except Exception as e:
                        msg = "%s: %s: %s" % ("required" if required else "optional", name, "%s: %s" % (type(e).__name__, e))
                        (errors if required else warnings).append(msg)
                        steps_out[name] = {"error": msg}
                        if getattr(e, "details", None):          # e.g. the symbols whose split check is unresolved
                            steps_out[name]["details"] = e.details
                        print("step %s FAILED: %s" % (name, msg))
                        if name == "nse":
                            nse_ok = False
                n = steps_out.get("nse") or {}
                if n.get("fetch_failed_past_days"):
                    errors.append("required: NSE files failed to download for past days: %s (retried next run)" % sorted(n["fetch_failed_past_days"]))
                if n.get("settle_problems"):
                    errors.append("required: NSE data incomplete from %s: %s" % (n["settle_problems"][0]["date"], n["settle_problems"][0]["segments"]))
                if nse_ok and n.get("settled_through") and all("error" not in (steps_out.get(k) or {}) for k in ("futures", "index")):
                    _publish_manifest(root, run_id, n["settled_through"])   # the watermark advances only here
            dates = dataset_dates(root)
            forward = None
            if not errors:
                ts = time.time()
                forward = S["track"](root, cfg["track"], protocol)
                timings["track"] = round(time.time() - ts, 1)
                print("step track ok (%.0f s)" % timings["track"])
            stale = staleness(dates, forward, warnings, errors)
            paper = S["paper"](root, cfg, protocol) if forward is not None and not errors else None
            code = FAILED if errors else (DEGRADED if warnings else OK)
            now = _dt.datetime.now(_dt.timezone.utc)
            doc = {"status": STATUS[code], "exit_code": code, "run_id": run_id, "generated_at": now.isoformat(),
                   "generated_ist": cal.to_ist(now).strftime("%Y-%m-%d %H:%M"), "dates": dates, "errors": errors,
                   "warnings": warnings, "steps": steps_out, "forward": forward, "stale": stale, "paper": paper,
                   "forward_from": str(R.D.periods(protocol)["forward"][0]), "timings_s": timings,
                   "index_status": index_status(root, dates)}
            _write_reports(root, doc)
            print("run %s %s" % (run_id, STATUS[code]))
    except Exception as e:                      # anything unforeseen still ends in a report and a record
        code = FAILED
        errors.append("required: run crashed: %s: %s" % (type(e).__name__, e))
        try:
            dates = dataset_dates(root)
        except Exception:
            dates = {}
        doc = {"status": "FAILED", "exit_code": code, "run_id": run_id, "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
               "generated_ist": "", "dates": dates, "errors": errors, "warnings": warnings, "steps": steps_out, "forward": None,
               "stale": {}, "paper": None}
        try:
            _write_reports(root, doc)
        except Exception:
            pass
    finally:
        finished = _dt.datetime.now(_dt.timezone.utc)
        RT.record_run(live, {"run_id": run_id, "command": argv or sys.argv, "started_at": started.isoformat(),
                             "finished_at": finished.isoformat(), "duration_s": round(time.time() - t0, 1), "timings_s": timings,
                             "status": STATUS[code],
                             "exit_code": code, "dates": (doc or {}).get("dates"), "warnings": warnings, "errors": errors,
                             "records": {k: ({x: y for x, y in v.items() if x in ("files_fetched", "futidx_rows", "optidx_rows", "settled_through", "details")}
                                             if isinstance(v, dict) else None) for k, v in steps_out.items()},
                             "sources": {"nse": "nsearchives.nseindia.com bhavcopies",
                                         "index": "NSE F&O bhavcopy underlying price (protocol v19)", "reference": "NSE Nifty 500 list"}})
        lock.release()
    return code, doc


def _publish_manifest(root, run_id, settled):
    man = _manifest(root)
    if man.get("complete_through") and settled < man["complete_through"]:
        return                                  # never move the watermark backwards
    pr = Path(root) / "processed"
    man = {"complete_through": settled, "run_id": run_id, "published_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
           "datasets": {n: str(_max_date(pr / f)) if (pr / f).exists() else None
                        for n, f in (("cash", "cash_eq_adjusted.parquet"), ("cash_exit_series", "cash_exit_series_adjusted.parquet"),
                                     ("futures", "futidx.parquet"), ("options", "optidx.parquet"))}}
    cov = index_coverage(root)
    for name, index in INDEX_DATASETS:
        man["datasets"][name] = (cov.get(index) or {}).get("last")
    publish_text(pr / "manifest.json", json.dumps(man, indent=1))


def _write_reports(root, doc):
    folder = Path(root) / "live" / "reports"
    md = _md(doc)
    name = (doc["dates"] or {}).get("nse_watermark") or (doc["dates"] or {}).get("cash") or "undated"
    if doc["status"] == "FAILED":
        name = "%s-FAILED-%s" % (name, doc["run_id"])
    publish_text(folder / ("%s.json" % name), json.dumps(doc, indent=1, default=str))
    publish_text(folder / ("%s.md" % name), md)
    publish_text(folder / "latest.md", md)
    publish_text(folder / "latest_status.json", json.dumps({k: doc[k] for k in ("status", "exit_code", "run_id", "generated_at", "dates",
                                                                                "errors", "warnings")}, indent=1, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.live")
    ap.add_argument("cmd", choices=["daily", "status"])
    ap.add_argument("--root", default="data")
    ap.add_argument("--no-target-shadow", action="store_true", help="skip prospective paper target coordination")
    ap.add_argument("--no-qualification", action="store_true", help="skip offline intraday qualification monitor")
    offline = ap.add_mutually_exclusive_group()
    offline.add_argument("--no-fetch", action="store_true")
    offline.add_argument("--refresh-from-cache", action="store_true")
    ap.add_argument("--quarantine-unresolved", action="store_true",
                    help="with --refresh-from-cache, exclude symbols lacking cached split verification")
    a = ap.parse_args(argv)
    if a.quarantine_unresolved and not a.refresh_from_cache:
        ap.error("--quarantine-unresolved requires --refresh-from-cache")
    if a.cmd == "daily":
        fetch = not (a.no_fetch or a.refresh_from_cache)
        def execute():
            return daily(a.root, fetch, argv=["python", "-m", "india_quant.live"] + list(argv or sys.argv[1:]),
                         refresh_from_cache=a.refresh_from_cache, quarantine_unresolved=a.quarantine_unresolved,
                         phase=job.phase if fetch else None)
        if fetch:
            from ..ops.collection_job import CollectionJob
            job = CollectionJob(Path(a.root) / "live", "nse")
            code, doc = job.run(execute)
        else:
            code, doc = execute()
        if doc:
            print(_md(doc))
        # The scheduled CLI run coordinates the existing paper-only target
        # books after publishing today's data. Other roots and direct library
        # calls remain isolated. No quote download or live order route.
        from ..ops import homes, REPO
        h = homes()
        registered_root = Path(a.root).resolve() == h["data"].resolve()
        if code in (OK, DEGRADED) and not a.no_target_shadow and registered_root:
            from . import target_daily
            try:
                if target_daily.main(["--root", a.root, "--execute"]) != 0:
                    print("target shadow coordinator reported incomplete work; see its daily status")
                    code = DEGRADED
            except (Exception, SystemExit) as exc:
                print("target shadow coordinator failed: %s" % exc)
                code = DEGRADED
        # Existing daily task is a fallback for machines where the separate 00:45 task cannot be registered.
        # Only the registered workspace is eligible, and a locked/failed run never triggers extra work.
        if code in (OK, DEGRADED) and not a.no_qualification and registered_root:
            from ..ops import qualification
            try:
                result = qualification.refresh(REPO, h, _today_ist())
                print("qualification monitor: %s" % result['state'])
                if result['state'] in ('AUDIT ERROR', 'WAITING FOR VERIFIED CALENDAR'):
                    code = DEGRADED
            except Exception as exc:
                print("qualification monitor failed: %s" % exc)
                code = DEGRADED
        return code
    p = Path(a.root) / "live" / "reports" / "latest.md"
    print(p.read_text(encoding="utf-8") if p.exists() else "no report yet: run daily first")
    return 0
