"""python -m india_quant.broker.kotak COMMAND     (step 1: record Kotak Neo market data; no orders; docs/MARKET_FEED.md)

  record [--symbols A,B | --symbols-file F | --top N --data-root ../qdata] [--tokens nse_cm|2885,...]
         [--index "Nifty 50,Nifty Bank"] [--mode scrips|lite|depth] [--until 15:40] [--home DIR] [--force]
                       log in (you type the credentials), resolve symbols with today's scrip master, record until --until
  report [--date YYYY-MM-DD] [--home DIR]
                       decode a recorded day from its raw frames: ticks, gaps, duplicates, reconnects, timestamp unit
  resolve --scrip-file F --symbols A,B
                       offline: which tokens a saved scrip master gives these symbols
  preflight [--symbols A,B] [--index "Nifty 50"] [--hold SECONDS] [--home DIR]
                       closed-market check (preflight.py): login, scrip master, classified universe, socket auth,
                       subscriptions and acknowledgements, a deliberate disconnect and resubscription, and a scan of
                       everything written for the session's secrets; 12 checks, PASS / FAIL / NOT OBSERVED
  verify-account --ledger PATH --expected-positions PATH
                       reconcile current-session orders and positions and check pending DAY stop quantities
  verify-holdings --expected-holdings PATH
                       read-only comparison of cash holdings and sellable quantities

Credentials (access token, mobile number, UCC, TOTP, MPIN) are typed at hidden prompts for each run: nothing is echoed,
nothing comes from the command line or the environment (so nothing reaches shell history or a process listing), and
nothing is saved. On a terminal that cannot hide input, Python's getpass warns before reading. --home defaults to
$INDIA_QUANT_FEED_HOME, else <repository>/../market_feed/kotak: outside the repository, qdata and every engine home.
"""

import argparse
import datetime as _dt
import getpass
import json
import logging
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def default_home():
    return Path(os.environ.get("INDIA_QUANT_FEED_HOME") or REPO.parent / "market_feed" / "kotak")


def nightly_day(data_root, today, *, now=None):
    """Newest published session; today's official reference is eligible only after recorder cutoff (IST)."""
    from ... import calendar as cal
    from ...ops.alerts import last_nightly_session
    cap = today - _dt.timedelta(days=1)
    done = last_nightly_session(data_root) if data_root else None
    if (now is not None and done == today and cal.session(today) is not None
            and now >= _dt.time.fromisoformat(cal.recorder_cutoff(today))):
        cap = today
    d = min(cap, done) if done else cap
    for _ in range(15):
        if cal.session(d) is not None:
            return d
        d -= _dt.timedelta(days=1)
    return cap


def qualification_day(now):
    """Latest independently completed regular session, regardless of reference publication."""
    from ... import calendar as cal
    from ...ops.qualification import START, END
    now=cal.to_ist(now)
    day=min(now.date(),END)
    if day==now.date() and now.time()<_dt.time.fromisoformat(cal.recorder_cutoff(day)):
        day-=_dt.timedelta(days=1)
    while day>=START:
        primary=cal.primary_session(day)
        if primary is None:raise cal.CalendarError('Unverified qualification calendar: '+str(day))
        if primary and cal.is_trading_day(day):return day
        day-=_dt.timedelta(days=1)
    return None


def _today():
    from ... import calendar as cal
    return _dt.datetime.now(cal.ist()).date()


def top_symbols(data_root, n, ref=None):
    """The n EQ-series symbols with the largest traded value in the last processed NSE session (read-only). With a
    broker.universe Reference, only classified EQUITY counts (the EQ series also carries ETFs such as LIQUIDBEES):
    -> (symbols, last date, {dropped symbol: why})."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from .. import universe as U
    p = Path(data_root) / "processed" / "cash_eq_adjusted.parquet"
    last = pc.max(pq.read_table(p, columns=["date"])["date"]).as_py()
    t = pq.read_table(p, columns=["date", "symbol", "close_raw", "volume"], filters=[("date", "=", last)])
    tv = pc.multiply(t["close_raw"], pc.cast(t["volume"], "double")).to_pylist()
    ranked = [s for _, s in sorted(zip(tv, t["symbol"].to_pylist()), reverse=True)]
    if ref is None:
        return ranked[:n], last, {}
    kept, dropped = U.eligible_symbols(ranked, ref, n)
    return kept, last, dropped


def default_data_root():
    p = REPO.parent / "qdata"
    return p if (p / "processed" / "instruments_cash.parquet").exists() else None


# the TOTP is asked LAST: the login is sent the moment it is typed, inside its 30-second window
CREDENTIALS = (("access_token", "access token"), ("mobile", "registered mobile (10 digits; +91 optional)"),
               ("ucc", "UCC (client code)"), ("mpin", "MPIN"),
               ("totp", "TOTP (the 6 digits in the authenticator NOW; the login is sent as soon as you press Enter)"))


def _access_token(*, unattended=False):
    """The access token: from the stored unattended login when there is one (vault.py), else asked, hidden."""
    from . import vault as V
    v = V.load(strict=True) if unattended else V.load()
    if v:
        print("using the access token stored in Windows Credential Manager")
        return v["access_token"]
    if unattended or sys.stdin is None or not sys.stdin.isatty():
        raise V.VaultError("No stored access token; unattended market-data run cannot prompt for credentials")
    return _ask("access token")


def _ask(label):
    """One credential, read without echo. Never from the environment or the command line."""
    return getpass.getpass("%s (hidden): " % label)


def _verify_account(ledger_path, positions_path):
    import sqlite3
    from ...paper.ledger import Ledger, LedgerError
    from . import account, vault
    from .session import KotakLoginError, KotakReportError, KotakSession

    ledger = None
    try:
        expected = json.loads(positions_path.read_text(encoding="utf-8"))
        if not isinstance(expected, dict) or any(type(qty) is not int or key.count("|") != 2
                                                 for key, qty in expected.items()):
            raise KotakReportError("expected positions need segment|symbol|product keys and integer quantities")
        ledger = Ledger(ledger_path, read_only=True)
        creds = vault.login_items(strict=sys.platform == "win32" and not sys.stdin.isatty())
        if creds is None:
            if not sys.stdin.isatty():
                raise KotakReportError("Kotak login needs stored credentials or an interactive terminal")
            creds = {name: _ask(label) for name, label in CREDENTIALS}
        session = KotakSession().login(**creds)
        del creds
        result = account.verify(session, ledger, expected)
    except (KotakReportError, LedgerError, vault.VaultError) as exc:
        print(json.dumps({"verified": False, "reason": str(exc)}))
        return 1
    except (KotakLoginError, OSError, ValueError, sqlite3.Error) as exc:
        print(json.dumps({"verified": False, "reason": f"account check failed ({type(exc).__name__})"}))
        return 1
    finally:
        if ledger is not None:
            ledger.close()
    result["verified"] = result["reconciled"] and result["stop_quantity_verified"]
    print(json.dumps(result, indent=2))
    return 0 if result["verified"] else 1


def _verify_snapshot(path, kind):
    from . import account, vault
    from .session import KotakLoginError, KotakReportError, KotakSession
    try:
        expected = json.loads(path.read_text(encoding="utf-8"))
        if kind == "holdings":
            account.expected_holdings(expected)
        else:
            account.expected_limits(expected)
        creds = vault.login_items(strict=sys.platform == "win32" and not sys.stdin.isatty())
        if creds is None:
            if not sys.stdin.isatty():
                raise KotakReportError("Kotak login needs stored credentials or an interactive terminal")
            creds = {name: _ask(label) for name, label in CREDENTIALS}
        session = KotakSession().login(**creds)
        del creds
        result = (account.verify_holdings if kind == "holdings" else account.verify_limits)(session, expected)
    except (KotakReportError, vault.VaultError) as exc:
        print(json.dumps({"verified": False, "reason": str(exc)}))
        return 1
    except (KotakLoginError, OSError, ValueError) as exc:
        print(json.dumps({"verified": False, "reason": f"{kind} check failed ({type(exc).__name__})"}))
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["verified"] else 1


def _parser():
    ap = argparse.ArgumentParser(prog="python -m india_quant.broker.kotak")
    ap.add_argument("cmd", choices=["record", "report", "resolve", "preflight", "history", "history-probe",
                                           "nightly", "quality", "chain", "chain-report",
                                           "autologin-setup", "autologin-test", "autologin-remove", "verify-account", "verify-holdings", "verify-limits"])
    ap.add_argument("--hold", type=float, default=20.0, help="preflight: seconds to keep receiving after the reconnect")
    ap.add_argument("--symbols")
    ap.add_argument("--symbols-file")
    ap.add_argument("--top", type=int)
    ap.add_argument("--data-root")
    ap.add_argument("--tokens")
    ap.add_argument("--index", default="Nifty 50,Nifty Bank")
    ap.add_argument("--mode", default="scrips", choices=["scrips", "lite", "depth"])
    ap.add_argument("--until", help="override the date-effective recorder cutoff (IST HH:MM)")
    ap.add_argument("--home")
    ap.add_argument("--date")
    ap.add_argument("--scrip-file")
    ap.add_argument("--force", action="store_true", help="record on a day the NSE calendar does not list as a session")
    ap.add_argument("--interval", default="5min", help="history: 1min 3min 5min 10min 15min 30min 60min D W")
    ap.add_argument("--from", dest="date_from", help="history: first date (default: as far back as --years)")
    ap.add_argument("--to", dest="date_to", help="history: last date (default: yesterday)")
    ap.add_argument("--years", type=float, default=2.0, help="history: how far back when --from is not given")
    ap.add_argument("--history-home", help="history: the store (default ../market_history/kotak)")
    ap.add_argument("--refetch", action="store_true", help="history: fetch even symbols already stored (fills gaps)")
    ap.add_argument("--qualification-only", action="store_true", help="nightly: frozen prospective symbols and index, 5-minute candles only")
    ap.add_argument("--unattended", action="store_true", help="nightly: never prompt for an access token")
    ap.add_argument("--ledger", type=Path, help="verify-account: dedicated broker submission ledger")
    ap.add_argument("--expected-positions", type=Path, help="verify-account: JSON mapping segment|symbol|product to net units")
    ap.add_argument("--expected-holdings", type=Path, help="verify-holdings: JSON with total and sellable units")
    ap.add_argument("--expected-limits", type=Path, help="verify-limits: JSON with exact INR string fields")
    return ap


def main(argv=None):
    ap = _parser()
    a = ap.parse_args(argv)
    if a.unattended and a.cmd != "nightly":
        ap.error("--unattended is for nightly only")
    if a.qualification_only and a.cmd != "nightly":
        ap.error("--qualification-only is for nightly only")
    if a.cmd == "verify-holdings":
        if a.expected_holdings is None:
            ap.error("verify-holdings needs --expected-holdings")
        return _verify_snapshot(a.expected_holdings, "holdings")
    if a.cmd == "verify-limits":
        if a.expected_limits is None:
            ap.error("verify-limits needs --expected-limits")
        return _verify_snapshot(a.expected_limits, "limits")
    if a.cmd == "verify-account":
        if a.ledger is None or a.expected_positions is None:
            ap.error("verify-account needs --ledger and --expected-positions")
        return _verify_account(a.ledger, a.expected_positions)
    home = Path(a.home) if a.home else default_home()
    from . import instruments as I

    if a.cmd == "resolve":
        if not (a.scrip_file and a.symbols):
            ap.error("resolve needs --scrip-file and --symbols")
        refs, problems = I.resolve(a.scrip_file, a.symbols.split(","))
        print(json.dumps({"resolved": [r.__dict__ for r in refs], "problems": problems}, indent=1))
        return 0 if not problems else 1

    if a.cmd == "report":
        from ...data.atomic import publish_text
        from . import report as R
        day = _dt.date.fromisoformat(a.date) if a.date else _today()
        r = R.report(home, day)
        if not r["files"]:
            print("no recording for %s in %s" % (day, home))
            return 1
        publish_text(home / day.isoformat() / "report.json", json.dumps(r, indent=1, default=str))
        print(R.summary_text(r))
        print("full report: %s" % (home / day.isoformat() / "report.json"))
        return 0

    if a.cmd == "preflight":
        return _preflight(a, ap, home)

    if a.cmd in ("history", "history-probe", "nightly", "quality", "chain", "chain-report"):
        from . import vault as V
        handler = _history if a.cmd in ("history", "history-probe") else (
            _nightly if a.cmd in ("nightly", "quality") else _chain)
        try:
            if a.cmd == "nightly":
                from ...ops.collection_job import CollectionJob
                from .history import DEFAULT_HOME
                job = CollectionJob(a.history_home or DEFAULT_HOME, "kotak")
                return job.run(lambda: handler(a, ap, home, phase=job.phase))
            return handler(a, ap, home)
        except V.VaultError as e:
            print("refused: %s" % e)
            return 1

    if a.cmd.startswith("autologin"):
        from . import vault as V
        from .session import KotakLoginError, KotakSession
        if a.cmd == "autologin-setup":
            return V.setup()
        try:
            if a.cmd == "autologin-remove":
                print("removed" if V.remove() else "nothing was stored")
                return 0
            creds = V.login_items(strict=True)
        except V.VaultError as e:
            print("refused: %s" % e)
            return 1
        if creds is None:
            print("nothing stored: run python -m india_quant.broker.kotak autologin-setup")
            return 1
        try:
            s = KotakSession().login(**creds)
        except KotakLoginError as e:
            print("login refused: %s" % e)
            return 1
        finally:
            del creds
        print("ok: logged in with the stored login (%s); nothing else was done" % ("session valid" if s.is_valid() else "?"))
        return 0

    # record
    from .recorder import Recorder
    prepared = _prepare(a, ap, home)
    if isinstance(prepared, int):
        return prepared
    s, refs, indices, until, today, universe = prepared
    print("recording %d instruments (%s) and %d indices into %s until %s; Ctrl+C stops" % (
        len(refs), a.mode, len(indices), home / today.isoformat(), a.until))
    reason = Recorder(home, s, refs, mode=a.mode, indices=indices, until=until, universe=universe).run()
    print("recorder stopped: %s" % reason)
    print("report: python -m india_quant.broker.kotak report --date %s" % today)
    return 0 if not reason.startswith("auth") else 1


def _latest_scrip_file(home):
    files = sorted(Path(home).glob("*/instruments/nse_cm*.csv"))
    return files[-1] if files else None


def _history(a, ap, home):
    """Kotak's historical candles into ../market_history/kotak (history.py). Only the access token is asked, hidden."""
    from . import history as H
    from . import instruments as I
    symbols = [x.strip().upper() for x in (a.symbols or "").split(",") if x.strip()]
    if a.symbols_file:
        symbols += [x.strip().upper() for x in Path(a.symbols_file).read_text(encoding="utf-8").split() if x.strip()]
    if a.top:
        data_root = Path(a.data_root) if a.data_root else default_data_root()
        if data_root is None:
            ap.error("--top needs a readable --data-root")
        from .. import universe as U
        top, last, _ = top_symbols(data_root, a.top, U.Reference.from_qdata(data_root))
        symbols += [x for x in top if x not in symbols]
    indices = [x.strip() for x in (a.index or "").split(",") if x.strip()]
    if a.cmd == "history-probe" and not symbols:
        symbols = ["RELIANCE"]
    if not symbols and not indices:
        ap.error("history needs --symbols, --symbols-file, --top or --index")
    store = Path(a.history_home) if a.history_home else H.DEFAULT_HOME
    print("Kotak Neo historical data (market data only). Only the ACCESS TOKEN is needed (the one from the Neo app's "
          "Trade API page); nothing you type is saved or shown.")
    token = _access_token()
    try:
        client = H.Client(token)
    except H.HistoryError as e:
        print("refused: %s" % e)
        return 1
    del token
    scrip = Path(a.scrip_file) if a.scrip_file else _latest_scrip_file(home)
    if scrip is None:
        try:
            scrip = I.download(H.BASE_URL, client._token, "nse_cm", store / "instruments")
        except Exception as e:
            print("scrip master not available (%s): pass --scrip-file" % client._scrub(e))
            return 1
    refs, problems = I.resolve(scrip, symbols) if symbols else ([], {})
    for sym, why in sorted(problems.items()):
        print("  skipped %s: %s" % (sym, why))
    targets = [(r.symbol, r.key) for r in refs] + [(x, "nse_cm|%s" % x) for x in indices]
    if a.cmd == "history-probe":
        out = []
        for sym, neo in targets[:3]:
            r = H.probe(client, neo, a.interval)
            out.append(dict(r, symbol=sym))
            print("%s %s: earliest window with data %s" % (sym, a.interval, r["earliest_window_with_data"]))
            for w in r["windows"]:
                print("   %s .. %s: %s" % w)
        p = store / ("probe-%s-%s.json" % (a.interval, _today()))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
        print("written: %s (%d requests)" % (p, client.requests))
        return 0
    end = _dt.date.fromisoformat(a.date_to) if a.date_to else _today() - _dt.timedelta(days=1)
    if a.date_from == "auto":             # probe how far back Kotak serves this interval, then fetch from there
        floor = end - _dt.timedelta(days=int(a.years * 365))
        r = H.probe(client, targets[0][1], a.interval, today=end)
        earliest = r["earliest_window_with_data"]
        print("probe on %s: earliest window with data %s" % (targets[0][0], earliest))
        start = max(earliest, floor) if earliest else end - _dt.timedelta(days=730)
    else:
        start = _dt.date.fromisoformat(a.date_from) if a.date_from else end - _dt.timedelta(days=int(a.years * 365))
    print("fetching %d instruments, %s, %s .. %s, into %s" % (len(targets), a.interval, start, end, store / a.interval))
    total, failed, skipped = 0, {}, 0
    for sym, neo in targets:
        r = H.fetch(client, store, sym, neo, a.interval, start, end, resume=not a.refetch)
        total += r["candles"]
        skipped += 1 if r.get("skipped") else 0
        if r["errors"]:
            failed[sym] = r["errors"][:3]
    print("done: %d candles, %d requests, %d already stored; %d instruments with errors" % (
        total, client.requests, skipped, len(failed)))
    for sym, errs in failed.items():
        print("  %s: %s" % (sym, errs[0]))
    return 0 if total or skipped else 1


def _nightly(a, ap, home, *, phase=lambda name: None):
    """nightly: fetch the month's liquid100 members and the two indices up to --date, then check them (nightly.py).
    quality: only the bhavcopy check, on what is stored (--symbols or every stored stock, --from .. --date)."""
    from . import history as H
    from . import instruments as I
    from . import nightly as N
    from . import quality as Q
    phase("session selection")
    store = Path(a.history_home) if a.history_home else H.DEFAULT_HOME
    data_root = Path(a.data_root) if a.data_root else default_data_root()
    if data_root is None:
        ap.error("needs a readable --data-root (qdata)")
    from ... import calendar as cal
    now = _dt.datetime.now(cal.ist())
    if a.qualification_only:
        completed=qualification_day(now)
        day=_dt.date.fromisoformat(a.date) if a.date else completed
        if day is None:
            print('No completed prospective qualification session yet')
            return 0
    else:
        day = _dt.date.fromisoformat(a.date) if a.date else nightly_day(data_root, now.date(), now=now.time())
    if a.cmd == "quality":
        syms = [x.strip().upper() for x in (a.symbols or "").split(",") if x.strip()] or             sorted(p.stem for p in (store / "5min").glob("*.parquet") if not p.stem.startswith("NIFTY"))
        start = _dt.date.fromisoformat(a.date_from) if a.date_from else day - _dt.timedelta(days=30)
        r = Q.run(store, data_root, syms, start, day)
        p = Q.write_report(store, r)
        print("%d stock-days: %d ok, %d quarantined, %d truncated, %d without a bhavcopy; failed checks %s; report %s" % (
            r["totals"]["days"], r["totals"]["ok"], r["totals"]["quarantined"], r["totals"]["truncated"],
            r["totals"]["no_bhavcopy"], r["failed_checks"], p))
        return 0
    if a.qualification_only:
        from ...ops.qualification import START, required_symbols
        if not required_symbols(day):
            print("No prospective qualification session in scope for %s" % day)
            return 0
        if completed is None or day > completed or cal.primary_session(day) is not True or not cal.is_trading_day(day):
            print("Qualification collection requires a completed verified regular cash session")
            return 1
        if a.refetch and not a.date_from:
            ap.error("qualification gap repair requires --refetch --from YYYY-MM-DD")
        repair_from = _dt.date.fromisoformat(a.date_from) if a.refetch else None
        if repair_from is not None and not START <= repair_from <= day:
            ap.error("qualification repair date must be within the prospective window")
        if repair_from is None:
            phase("local candle check")
            cached = N.run(None, store, data_root, day, None, qualification_only=True)
            if cached is not None:
                print("All qualification candles already stored. Rechecked locally without broker login.")
                return _collection_exit(cached, True)
    else:
        repair_from = None
    print("Kotak Neo nightly data run for %s (market data only). Only the ACCESS TOKEN is needed; nothing you type is "
          "saved or shown." % day)
    phase("access token")
    token = _access_token(unattended=a.unattended)
    try:
        client = H.Client(token)
    except H.HistoryError as e:
        print("refused: %s" % e)
        return 1
    del token
    phase("instrument lookup")
    scrip = Path(a.scrip_file) if a.scrip_file else _latest_scrip_file(home)
    if scrip is None:
        try:
            scrip = I.download(H.BASE_URL, client._token, "nse_cm", store / "instruments")
        except Exception as e:
            print("scrip master not available (%s): pass --scrip-file" % client._scrub(e))
            return 1

    def resolve(symbols):
        refs, problems = I.resolve(scrip, symbols)
        return [(r.symbol, r.key) for r in refs], problems

    phase("candle collection")
    r = N.run(client, store, data_root, day, resolve, qualification_only=a.qualification_only, repair_from=repair_from)
    phase("quality check")
    t = r["totals"]
    print("nightly %s: %d members, %d requests; %d stock-days checked, %d quarantined, %d truncated; daily candles %d of "
          "%d match; %d fetch errors" % (day, r["members"], r["requests"], t["days"], t["quarantined"], t["truncated"],
                                         r["daily_candles"]["ok"], r["daily_candles"]["days"], len(r["fetch_errors"])))
    return _collection_exit(r, a.qualification_only)


def _collection_exit(r, qualification_only):
    if qualification_only:
        if r.get('quality_error') or r['totals']['quarantined'] or r['totals'].get('no_bhavcopy'):
            print("Qualification quality check failed. Inspect the dated quality report.")
            return 1
        if r.get('quality_pending_dates'):
            print("Candle quality pending NSE references for", len(r['quality_pending_dates']), "session(s)")
        if r["skipped"] or not r.get('collection_complete', False):
            return 1
    return int(bool(r["fetch_errors"]))


def _chain(a, ap, home):
    """chain: record NIFTY and BANKNIFTY option chains every 5 minutes until --until (chain.py, fix plan B14).
    chain-report: the largest gap between snapshots for --date (offline)."""
    from . import chain as C
    from . import history as H
    store = Path(a.history_home) if a.history_home else H.DEFAULT_HOME
    if a.cmd == "chain-report":
        day = _dt.date.fromisoformat(a.date) if a.date else _today()
        r = C.gaps(store, day)
        print(json.dumps(r, indent=1))
        return 0 if all(v["ok"] for v in r.values()) else 1
    until = _dt.time.fromisoformat(a.until or cal.recorder_cutoff(_today(), derivatives_only=True))
    print("Kotak Neo option chains (market data only), NIFTY and BANKNIFTY, nearest two expiries, ATM +- 20 strikes, every "
          "5 minutes until %s. Only the ACCESS TOKEN is needed; nothing you type is saved or shown." % until)
    token = _access_token()
    try:
        client = H.Client(token)
    except H.HistoryError as e:
        print("refused: %s" % e)
        return 1
    del token
    r = C.record(client, store, until=until)
    print("chain recorder done: %d snapshots, %d rows, %d requests" % (r["snapshots"], r["rows"], client.requests))
    print(json.dumps(C.gaps(store, _today()), indent=1))
    return 0


def _preflight(a, ap, home):
    """The closed-market preflight (preflight.py): 12 checks, a deliberate disconnect, a secret scan of what it wrote."""
    from ...data.atomic import publish_text
    from ...live.runtime import LockHeld, RunLock
    from . import preflight as PF
    a.force = True                        # a preflight is for a day without a session (it never claims market data)
    if a.until is None:
        a.until = "23:59"
    keep = {}
    prepared = _prepare(a, ap, home, keep=keep)
    if isinstance(prepared, int):
        keep.clear()
        return prepared
    s, refs, indices, until, today, universe = prepared
    secrets = dict(keep.pop("secrets", {}), session_token=s._token, sid=s._sid, access_token=s._access_token)
    lock = RunLock(home / "recorder.lock")
    try:
        lock.acquire()
    except LockHeld as e:
        print("a recorder is running (%s): the preflight needs the feed home to itself" % e)
        return 1
    try:
        print("preflight: connecting, subscribing %d instruments and %d indices, then a deliberate disconnect" % (
            len(refs), len(indices)))
        rep = PF.run(s, refs, indices, home, scrip=keep.get("scrip"), universe=universe, hold_seconds=a.hold)
    finally:
        lock.release()
    day = home / today.isoformat()
    jpath = Path(rep.pop("journal_path"))
    out = jpath.parent / ("preflight-%s.json" % _dt.datetime.now().strftime("%H%M%S"))
    body = json.dumps(rep, indent=1, default=str)
    files = [jpath, jpath.with_suffix(".meta.json")] + sorted(day.glob("universe-*.json"))
    found, short = PF.scan_for_secrets(files, secrets, texts=[body, PF.text(rep)])
    rep["checks"]["12 secrets redacted"] = {
        "result": PF.PASS if not found else PF.FAIL,
        "detail": ("no secret in the journal, meta, universe or report" if not found else "; ".join(found)) +
                  ("; not scannable (too short to tell from data): %s" % ", ".join(short) if short else "")}
    secrets.clear()
    publish_text(out, json.dumps(rep, indent=1, default=str))
    print(PF.text(rep))
    print("report: %s" % out)
    return 0 if all(r["result"] == PF.PASS for r in rep["checks"].values()) else 1


def record_arguments(argv):
    """For another command that records (python -m india_quant.intraday live): the record options, the calendar check,
    the hidden-prompt login and the instrument resolution. -> (session, refs, indices, until, today, universe), or None."""
    ap = _parser()
    a = ap.parse_args(["record"] + list(argv))
    home = Path(a.home) if a.home else default_home()
    prepared = _prepare(a, ap, home)
    return None if isinstance(prepared, int) else prepared


def _prepare(a, ap, home, keep=None):
    """The calendar check, the symbols, the login, the instrument resolution and the classified universe (written to
    <home>/<date>/universe-<HHMMSS>.json; broker.universe). -> (session, refs, indices, until, today, universe), or an
    exit code."""
    from ... import calendar as cal
    from .. import universe as U
    from ...data.atomic import publish_text
    from ..feed import InstrumentRef
    from . import instruments as I
    from .session import KotakLoginError, KotakSession
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    today = _today()
    if cal.session(today) is None and not a.force:
        print("NSE has no session on %s (india_quant.calendar). Nothing recorded; --force records anyway." % today)
        return 1
    a.until = a.until or cal.recorder_cutoff(today)
    hh, mm = map(int, a.until.split(":"))
    until = _dt.datetime.combine(today, _dt.time(hh, mm), cal.ist())
    if _dt.datetime.now(cal.ist()) >= until:
        print("it is already past the stop time %s" % a.until)
        return 1
    symbols = []
    if a.symbols:
        symbols += [s.strip().upper() for s in a.symbols.split(",") if s.strip()]
    if a.symbols_file:
        symbols += [s.strip().upper() for s in Path(a.symbols_file).read_text(encoding="utf-8").split() if s.strip()]
    data_root = Path(a.data_root) if a.data_root else default_data_root()
    ref = None
    if data_root is not None:
        try:
            ref = U.Reference.from_qdata(data_root)
        except Exception as e:
            print("NSE reference table not readable (%s): every instrument is UNKNOWN and none is tradable" % e)
    else:
        print("no NSE reference table (--data-root): every instrument is UNKNOWN and none is tradable")
    if a.top:
        if ref is None:
            ap.error("--top needs a readable --data-root (the ranking and the ETF check come from it)")
        top, last, dropped = top_symbols(data_root, a.top, ref)
        print("top %d classified equities by traded value on %s: %s" % (a.top, last, ", ".join(top)))
        for sym, why in dropped.items():
            print("  skipped %s: %s" % (sym, why))
        symbols += top
    tokens = I.parse_tokens(a.tokens) if a.tokens else []
    if not symbols and not tokens:
        ap.error("record needs --symbols, --symbols-file, --top or --tokens")

    from . import vault as V
    creds = V.login_items()                   # the user's decision of 20 Nov 2026: unattended login when stored
    if creds is not None:
        print("Kotak Neo login (market data only): using the login stored in Windows Credential Manager "
              "(python -m india_quant.broker.kotak autologin-remove to go back to typing it).")
    else:
        print("Kotak Neo login (market data only). Nothing you type is saved or shown.")
        creds = {name: _ask(label) for name, label in CREDENTIALS}
    try:
        s = KotakSession().login(**creds)
    except KotakLoginError as e:
        print("login refused: %s" % e)
        return 1
    if keep is not None:                  # the preflight's secret scan compares against them in memory, then drops them
        keep["secrets"] = dict(creds)
    del creds
    print("logged in: %r" % s)
    if not s.feed_url_from_login:
        print("NOTE: the login response gave no feedUrl; assuming the documented default %s" % s.feed_url)
    refs = list(tokens)
    resolved, problems, details = [], {}, {}
    if symbols:
        try:
            path = I.download(s.base_url, s.access_token(), "nse_cm", home / today.isoformat() / "instruments")
        except Exception as e:
            print("scrip master not available (%s): pass --tokens instead" % e)
            return 1
        if keep is not None:
            info = keep["scrip"] = {"path": str(path.name)}
            try:
                n, cols = 0, None
                for r in I.rows(path):
                    n += 1
                    cols = cols or sorted(r)
                info.update(rows=n, columns=cols)
            except I.ScripMasterError as e:
                info["error"] = str(e)
        try:
            resolved, problems = I.resolve(path, sorted(set(symbols)), details=details)
        except I.ScripMasterError as e:
            # the file's columns are not documented: when they are not what this code expects, say so and keep the file
            print("scrip master %s cannot be read: %s" % (path, e))
            print("the file is kept for inspection; record with --tokens nse_cm|<token>,... until the columns are mapped")
            if not tokens:
                return 1
            resolved, problems = [], {}
        for sym, why in sorted(problems.items()):
            print("not recorded: %s: %s" % (sym, why))
        refs += resolved
        print("scrip master %s: %d of %d symbols resolved" % (path.name, len(resolved), len(set(symbols))))
    if not refs:
        print("no instrument to record")
        return 1
    indices = [InstrumentRef("nse_cm", n.strip(), n.strip().upper()) for n in (a.index or "").split(",") if n.strip()]
    # raw --tokens carry no NSE symbol: recorded, never classified, never tradable
    universe = U.build(symbols, resolved, problems, ref, indices,
                       broker_isins={k: v.get("pISIN") for k, v in details.items() if v.get("pISIN")})
    for r in tokens:
        universe["instruments"][r.key] = {"symbol": None, "key": r.key, "token": r.token, "segment": r.segment,
                                          "class": U.UNKNOWN, "reason": "given as a raw token: no NSE symbol to classify",
                                          "orderable": False, "eligible": False}
    print(U.text(universe))
    stamp = _dt.datetime.now(cal.ist()).strftime("%H%M%S")
    publish_text(home / today.isoformat() / ("universe-%s.json" % stamp), json.dumps(universe, indent=1, default=str))
    return s, refs, indices, until, today, universe


if __name__ == "__main__":
    sys.exit(main())
