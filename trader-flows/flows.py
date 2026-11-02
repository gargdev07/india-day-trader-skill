#!/usr/bin/env python3
"""Smart-money flows for trader-flows: who is buying and selling in Indian
markets, from public exchange and depository files. Standard library only.

    python3 flows.py deals                          # bulk + block deals, last session
    python3 flows.py deals --symbols SWIGGY,INFY    # or --watchlist trader/watchlist.json
    python3 flows.py deals --min-cr 50 --kind block # only block deals of Rs 50 crore or more
    python3 flows.py fii                            # FPI cash flow + FII/DII/Pro/Client F&O positions
    python3 flows.py fii --days 10                  # ten sessions of positioning
    python3 flows.py sast                           # promoter / acquirer filings (Reg 29) + insider feed
    python3 flows.py sast --symbols RELIANCE --hours 72

deals   NSE's bulk deals (one client trading more than 0.5% of a company's
        shares in a day) and block deals (a single trade of Rs 10 crore or
        more in the block windows, 8:45-9:00 and 2:05-2:20 IST), last session:
          https://nsearchives.nseindia.com/content/equities/bulk.csv
          https://nsearchives.nseindia.com/content/equities/block.csv
        Value = quantity x price, in Rs crore. A fund, an FPI or a promoter
        on the list is a lead to read, not a signal to copy.

fii     Two sources:
          - NSDL's daily FPI report (foreign portfolio investors): gross
            purchases, sales and net investment in equity through the stock
            exchanges, Rs crore, for the latest reported day.
            https://www.fpi.nsdl.co.in/web/Reports/Latest.aspx
          - NSE's participant-wise open interest in equity derivatives, one
            file per session: long and short contracts of FIIs, DIIs,
            proprietary traders (Pro) and clients (retail and others) in index
            futures, index options and stock futures.
            https://nsearchives.nseindia.com/content/nsccl/fao_participant_oi_DDMMYYYY.csv
        Index futures net = long - short contracts; the long share is
        long / (long + short). Day-over-day change is the net's change.
        NSE's provisional FII/DII cash figures sit behind a bot check on
        nseindia.com, so this tool does not fetch them: look them up there.

sast    Disclosures under SEBI's takeover code, Regulation 29 (an acquirer,
        often the promoter group, crossing or moving 2% around 5%+ holdings)
        and NSE's insider-trading (SEBI PIT) RSS. Matched to your tickers by
        company name (trader/universe.txt). The insider feed is not always
        current; the tool prints its newest date so you can tell.
          https://nsearchives.nseindia.com/content/RSS/Sast_Regulation29.xml
          https://nsearchives.nseindia.com/content/RSS/Insider_Trading.xml

Offline: --offline DIR reads bulk.csv, block.csv, nsdl-fpi.html,
fao_participant_oi_DDMMYYYY.csv, sast.xml and insider.xml from DIR. --now
"2026-10-30 18:00" (IST) pins the clock. --json for machines. Exit code 0
when something was found, 1 when nothing was or it could not run.

Education and tooling: none of this says what to buy.
"""

import argparse
import csv
import datetime
import html.parser
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):  # the rupee sign on a Windows console
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UA = "Mozilla/5.0 (compatible; india-day-trader-skill/1.0)"
NSE_EQ = "https://nsearchives.nseindia.com/content/equities/%s.csv"
NSDL_FPI = "https://www.fpi.nsdl.co.in/web/Reports/Latest.aspx"
PART_OI = "https://nsearchives.nseindia.com/content/nsccl/fao_participant_oi_%s.csv"
SAST_RSS = "https://nsearchives.nseindia.com/content/RSS/Sast_Regulation29.xml"
INSIDER_RSS = "https://nsearchives.nseindia.com/content/RSS/Insider_Trading.xml"
PAUSE = 0.4
CRORE = 1e7
IST_HOURS = 5.5
PARTICIPANTS = ("FII", "DII", "Pro", "Client")
NAME_TAIL = re.compile(r"\s+(limited|ltd\.?|ltd|incorporated|inc\.?|corporation|corp\.?|company)$", re.I)
NSE_HOLIDAYS = {  # NSE circular 212/2025 (Dec 12, 2025) + CMTR 07/2026
    "2026-01-15", "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31", "2026-04-03", "2026-04-14",
    "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14", "2026-10-02", "2026-10-20", "2026-11-10",
    "2026-11-24", "2026-12-25",
}


def _core():
    """The shared india_quant core: installed (pip install -e .), or the repository this skill sits in.
    None when neither is there; the skill then keeps using its embedded copies."""
    for attempt in (0, 1):
        try:
            import india_quant.config  # noqa: F401
            import india_quant
            return india_quant
        except ImportError:
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if attempt or not os.path.isfile(os.path.join(root, "india_quant", "__init__.py")):
                return None
            sys.path.insert(0, root)
    return None


def _core_holidays(embedded):
    """(holidays, years, source): from the core's config/calendar/nse.json when available, else the
    embedded table. A broken core config falls back loudly, never silently."""
    core = _core()
    if core is None:
        return embedded, None, "embedded"
    try:
        from india_quant import config as _cfg
        doc = _cfg.load("calendar/nse.json")
        hol = {}
        for y in doc["years"].values():
            hol.update(y["holidays"])
        return (set(hol) if isinstance(embedded, set) else hol), tuple(sorted(int(y) for y in doc["years"])), \
            "india_quant"
    except Exception as e:  # noqa: BLE001  the skill must keep working; the note says why
        print("note: india_quant calendar unreadable (%s); using this skill's embedded holiday list" % e,
              file=sys.stderr)
        return embedded, None, "embedded (core config unreadable)"


NSE_HOLIDAYS, _CORE_YEARS, HOLIDAY_SOURCE = _core_holidays(NSE_HOLIDAYS)


class FlowsError(Exception):
    pass


# ---------------------------------------------------------------- basics

def now_ist(text=None):
    """--now (IST, no zone) or the real clock -> naive IST."""
    if text:
        try:
            return datetime.datetime.fromisoformat(text.strip())
        except ValueError:
            raise FlowsError('--now wants a time like "2026-10-30 18:00" (IST)')
    return datetime.datetime.utcnow() + datetime.timedelta(hours=IST_HOURS)


def trading_days_back(day, n, limit=20):
    """The n most recent weekday, non-holiday dates on or before `day`, newest first."""
    out, d = [], day
    while len(out) < n and limit:
        if d.weekday() < 5 and d.isoformat() not in NSE_HOLIDAYS:
            out.append(d)
        d -= datetime.timedelta(days=1)
        limit -= 1
    return out


class Fetcher(object):
    def __init__(self, offline=None):
        self.offline = offline
        self._last = 0.0

    def get(self, url, name):
        """-> text, or None for a 404 (a file that does not exist, like a holiday's)."""
        if self.offline:
            p = os.path.join(self.offline, name)
            if not os.path.isfile(p):
                return None
            with open(p, encoding="utf-8", errors="replace") as fh:
                return fh.read()
        gap = time.time() - self._last
        if gap < PAUSE:
            time.sleep(PAUSE - gap)
        self._last = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise FlowsError("HTTP %d for %s" % (e.code, url))
        except (urllib.error.URLError, OSError) as e:
            raise FlowsError("could not reach %s: %s" % (url.split("/")[2], getattr(e, "reason", e)))


def short_name(name):
    n = " ".join((name or "").split())
    while NAME_TAIL.search(n):
        n = NAME_TAIL.sub("", n)
    return n.strip(" ,.")


def norm_name(name):
    return re.sub(r"[^a-z0-9&]+", " ", short_name(name).lower()).strip()


def read_symbols(a):
    """--symbols or --watchlist -> set of NSE symbols, or None for everything."""
    if a.symbols:
        return {s.strip().upper() for s in re.split(r"[,\s]+", a.symbols) if s.strip()}
    if a.watchlist:
        if not os.path.isfile(a.watchlist):
            raise FlowsError("no watchlist at %s" % a.watchlist)
        with open(a.watchlist, encoding="utf-8") as fh:
            doc = json.load(fh)
        hits = doc.get("hits", doc) if isinstance(doc, dict) else doc
        return {str(h.get("symbol") if isinstance(h, dict) else h).upper() for h in hits}
    return None


def names_from_universe(path):
    out = {}
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            for ln in fh:
                if "|" in ln:
                    s, n = ln.rstrip("\n").split("|", 1)
                    out[s.strip().upper()] = n.strip()
    return out


def cr(x):
    return "{:,.1f}".format(x)


# ---------------------------------------------------------------- deals

def parse_deals(text, kind):
    """NSE bulk.csv / block.csv -> [deal]."""
    if not text or not text.strip():
        return []
    rows = list(csv.reader(io.StringIO(text.lstrip("﻿"))))
    hdr = [h.strip().lower() for h in rows[0]]

    def col(*words):
        for i, h in enumerate(hdr):
            if all(w in h for w in words):
                return i
        raise FlowsError("%s.csv has no %s column (header: %s)" % (kind, " ".join(words), ",".join(hdr)))
    ix = {"date": col("date"), "symbol": col("symbol"), "name": col("security"), "client": col("client"),
          "side": col("buy"), "qty": col("quantity"), "price": col("price")}
    out = []
    for r in rows[1:]:
        if len(r) <= max(ix.values()) or not r[ix["symbol"]].strip():
            continue
        try:
            qty = float(r[ix["qty"]].replace(",", ""))
            price = float(r[ix["price"]].replace(",", ""))
        except ValueError:
            continue
        out.append({"kind": kind, "date": r[ix["date"]].strip(), "symbol": r[ix["symbol"]].strip().upper(),
                    "name": r[ix["name"]].strip(), "client": " ".join(r[ix["client"]].split()),
                    "side": r[ix["side"]].strip().upper(), "qty": int(qty), "price": price,
                    "value_cr": round(qty * price / CRORE, 2)})
    return out


def cmd_deals(a, f):
    want = read_symbols(a)
    deals = []
    for kind in (("bulk", "block") if a.kind == "all" else (a.kind,)):
        text = f.get(NSE_EQ % kind, "%s.csv" % kind)
        if text is None:
            raise FlowsError("NSE has no %s.csv right now" % kind)
        deals += parse_deals(text, kind)
    merged = {}  # a block trade over 0.5% of the company is also a bulk deal: one trade, listed twice
    for d in deals:
        key = (d["date"], d["symbol"], d["client"], d["side"], d["qty"], d["price"])
        if key in merged:
            merged[key]["kind"] = "block+bulk"
        else:
            merged[key] = d
    deals = list(merged.values())
    dates = sorted({d["date"] for d in deals})
    shown = [d for d in deals if (want is None or d["symbol"] in want) and d["value_cr"] >= a.min_cr]
    shown.sort(key=lambda d: -d["value_cr"])
    by_sym = {}
    for d in shown:
        s = by_sym.setdefault(d["symbol"], {"symbol": d["symbol"], "name": d["name"], "buy_cr": 0.0, "sell_cr": 0.0})
        s["buy_cr" if d["side"] == "BUY" else "sell_cr"] += d["value_cr"]
    if a.json:
        print(json.dumps({"dates": dates, "deals": shown, "by_symbol": list(by_sym.values())}, indent=2))
        return 0 if shown else 1
    print("NSE bulk and block deals, %s: %d deals, %d shown%s."
          % (", ".join(dates) or "no date", len(deals), len(shown),
             (" (Rs %s crore or more)" % cr(a.min_cr)) if a.min_cr else ""))
    for d in shown[:a.show]:
        print("  %-10s %-12s %-4s %12s @ %10s  Rs %8s cr  %s"
              % (d["kind"], d["symbol"], d["side"], "{:,}".format(d["qty"]), "{:,.2f}".format(d["price"]),
                 cr(d["value_cr"]), d["client"][:48]))
    if len(shown) > a.show:
        print("  ... %d more (--show N, or --json)" % (len(shown) - a.show))
    net = sorted(by_sym.values(), key=lambda s: -abs(s["buy_cr"] - s["sell_cr"]))[:10]
    if net:
        print("Net by stock (buys minus sells in these deals, Rs crore):")
        for s in net:
            print("  %-12s %+9s  (bought %s, sold %s)" % (s["symbol"], cr(s["buy_cr"] - s["sell_cr"]),
                                                          cr(s["buy_cr"]), cr(s["sell_cr"])))
    print("A deal on this list is a lead to read, not a signal to copy. Not financial advice.")
    return 0 if shown else 1


# ---------------------------------------------------------------- fii

class _Rows(html.parser.HTMLParser):
    """Every <tr> of a page as a list of cell texts."""

    def __init__(self):
        html.parser.HTMLParser.__init__(self, convert_charrefs=True)
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join(self.cell.split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if any(self.row):
                self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data


def _amount(text):
    t = (text or "").replace(",", "").replace("Rs.", "").strip()
    neg = t.startswith("(") and t.endswith(")")
    try:
        v = float(t.strip("()"))
    except ValueError:
        return None
    return -v if neg else v


def parse_nsdl_fpi(text):
    """NSDL's Latest.aspx -> {"date", "gross_buy_cr", "gross_sell_cr", "net_cr", "net_usd_mn"} for equity
    through the stock exchanges, or raise."""
    p = _Rows()
    p.feed(text)
    for i, r in enumerate(p.rows):
        cells = [c for c in r if c]
        if len(cells) >= 6 and "Equity" in cells and "Stock Exchange" in cells:
            k = cells.index("Stock Exchange")
            nums = [_amount(c) for c in cells[k + 1:k + 5]]
            date = next((c for c in cells if re.match(r"^\d{2}-[A-Z][a-z]{2}-\d{4}$", c)), None)
            if None not in nums[:3]:
                return {"date": date, "gross_buy_cr": nums[0], "gross_sell_cr": nums[1], "net_cr": nums[2],
                        "net_usd_mn": nums[3]}
    raise FlowsError("NSDL's FPI page has no equity / stock exchange row (the layout changed?)")


def parse_participant_oi(text):
    """fao_participant_oi CSV -> {participant: {column: contracts}}."""
    lines = [ln for ln in text.lstrip("﻿").splitlines() if ln.strip()]
    start = next((i for i, ln in enumerate(lines) if ln.lower().startswith("client type")), None)
    if start is None:
        raise FlowsError("not a participant-wise OI file")
    rows = list(csv.reader(lines[start:]))
    hdr = [h.strip().lower() for h in rows[0]]
    out = {}
    for r in rows[1:]:
        who = r[0].strip()
        if who not in PARTICIPANTS:
            continue
        vals = {}
        for h, v in zip(hdr[1:], r[1:]):
            try:
                vals[h] = int(float(v.replace(",", "")))
            except ValueError:
                pass
        out[who] = vals
    if not out:
        raise FlowsError("participant-wise OI file has no FII / DII / Pro / Client rows")
    return out


def positioning(oi):
    """{participant: {...}} -> per participant: index futures long, short, net and long share;
    index options net calls (long - short) and net puts; stock futures net."""
    out = {}
    for who, v in oi.items():
        lf, sf = v.get("future index long", 0), v.get("future index short", 0)
        out[who] = {"idx_fut_long": lf, "idx_fut_short": sf, "idx_fut_net": lf - sf,
                    "idx_fut_long_pct": round(lf / (lf + sf) * 100, 1) if lf + sf else None,
                    "idx_call_net": v.get("option index call long", 0) - v.get("option index call short", 0),
                    "idx_put_net": v.get("option index put long", 0) - v.get("option index put short", 0),
                    "stk_fut_net": v.get("future stock long", 0) - v.get("future stock short", 0)}
    return out


def cmd_fii(a, f):
    now = now_ist(a.now)
    notes, fpi = [], None
    try:
        page = f.get(NSDL_FPI, "nsdl-fpi.html")
        if page is None:
            raise FlowsError("NSDL's page answered 404")
        fpi = parse_nsdl_fpi(page)
    except FlowsError as e:
        notes.append("FPI cash flow: %s" % e)
    # one more day than asked, so the oldest shown has a change
    days = []
    for d in trading_days_back(now.date() if now.hour >= 19 else now.date() - datetime.timedelta(days=1),
                               a.days + 1 + 3, limit=30):
        if len(days) == a.days + 1:
            break
        tag = d.strftime("%d%m%Y")
        text = f.get(PART_OI % tag, "fao_participant_oi_%s.csv" % tag)
        if text is None:
            continue
        try:
            days.append((d, positioning(parse_participant_oi(text))))
        except FlowsError as e:
            notes.append("%s: %s" % (d.isoformat(), e))
    if not days and not fpi:
        raise FlowsError("found neither the FPI report nor any participant OI file. " + "; ".join(notes))
    rows = []
    for i, (d, pos) in enumerate(days[:a.days]):
        prev = days[i + 1][1] if i + 1 < len(days) else None
        row = {"date": d.isoformat()}
        for who in PARTICIPANTS:
            p = dict(pos.get(who, {}))
            if prev and who in prev:
                p["idx_fut_net_chg"] = p["idx_fut_net"] - prev[who]["idx_fut_net"]
            row[who] = p
        rows.append(row)
    if a.json:
        print(json.dumps({"fpi_cash": fpi, "positioning": rows, "notes": notes}, indent=2))
        return 0
    if fpi:
        print("FPI cash, equity via the exchanges (NSDL, %s): bought Rs %s cr, sold Rs %s cr, net %s Rs %s cr."
              % (fpi["date"], cr(fpi["gross_buy_cr"]), cr(fpi["gross_sell_cr"]),
                 "BUY" if fpi["net_cr"] >= 0 else "SELL", cr(abs(fpi["net_cr"]))))
    if rows:
        print("Index futures positioning (contracts; net = long - short; chg = vs the session before):")
        print("  %-10s  %-24s  %-24s  %-24s" % ("session", "FII net (long %)  chg", "DII net  chg",
                                                "Client net  chg"))
        for r in rows:
            def cell(who):
                p = r[who]
                chg = p.get("idx_fut_net_chg")
                extra = (" (%s%%)" % p["idx_fut_long_pct"]) if who == "FII" else ""
                return ("%+d%s  %s" % (p["idx_fut_net"], extra, "-" if chg is None else "%+d" % chg))[:24]
            print("  %-10s  %-24s  %-24s  %-24s" % (r["date"], cell("FII"), cell("DII"), cell("Client")))
        last = rows[0]["FII"]
        print("Latest FII index options: calls net %+d, puts net %+d contracts; stock futures net %+d."
              % (last["idx_call_net"], last["idx_put_net"], last["stk_fut_net"]))
        print("FIIs long under about 30% of their index futures is a heavily short book; it can unwind fast.")
    for n in notes:
        print("note: %s" % n)
    print("NSE's provisional FII/DII cash numbers are on nseindia.com (behind a bot check; look them up there).")
    print("Flows explain the past; they do not predict the next day. Not financial advice.")
    return 0


# ---------------------------------------------------------------- sast / insider

def parse_feed(text, kind):
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as e:
        raise FlowsError("%s feed is not valid XML: %s" % (kind, e))
    out = []
    for it in root.iter("item"):
        def t(n):
            el = it.find(n)
            return " ".join((el.text or "").split()) if el is not None else ""
        when = None
        for fmt in ("%d-%b-%Y %H:%M:%S", "%d-%b-%Y %H:%M"):
            try:
                when = datetime.datetime.strptime(t("pubDate"), fmt)
                break
            except ValueError:
                pass
        out.append({"kind": kind, "company": t("title"), "detail": t("description"), "link": t("link"),
                    "time": when})
    return out


def cmd_sast(a, f):
    now = now_ist(a.now)
    want = read_symbols(a)
    names = names_from_universe(a.universe)
    wanted = None
    if want is not None:
        wanted = {norm_name(names[s]): s for s in want if s in names}
        missing = sorted(s for s in want if s not in names)
        if missing:
            print("note: no company name for %s (run trader-scanner universe); they cannot be matched"
                  % ", ".join(missing))
    by_name = {norm_name(n): s for s, n in names.items()}
    items, newest = [], {}
    for kind, url, name in (("SAST Reg 29", SAST_RSS, "sast.xml"), ("insider (PIT)", INSIDER_RSS, "insider.xml")):
        text = f.get(url, name)
        if text is None:
            print("note: NSE has no %s feed right now" % kind)
            continue
        got = parse_feed(text, kind)
        stamps = [i["time"] for i in got if i["time"]]
        newest[kind] = max(stamps).isoformat(sep=" ") if stamps else None
        items += got
    cutoff = now - datetime.timedelta(hours=a.hours)
    shown, seen = [], set()
    for it in items:
        key = norm_name(it["company"])
        if wanted is not None and key not in wanted:
            continue
        if it["time"] and it["time"] < cutoff:
            continue
        if (it["kind"], it["link"]) in seen:
            continue
        seen.add((it["kind"], it["link"]))
        it["symbol"] = (wanted or by_name).get(key)
        shown.append(it)
    shown.sort(key=lambda i: i["time"] or datetime.datetime.min, reverse=True)
    if a.json:
        print(json.dumps({"newest": newest, "items": [dict(i, time=i["time"].isoformat() if i["time"] else None)
                                                      for i in shown]}, indent=2))
        return 0 if shown else 1
    print("SEBI takeover-code (Reg 29) and insider-trading filings on NSE, last %g hours%s:"
          % (a.hours, "" if wanted is None else ", your tickers"))
    for it in shown[:a.show]:
        print("  %s  %-12s %-13s %s" % (it["time"].strftime("%Y-%m-%d %H:%M") if it["time"] else "time unknown",
                                        it["symbol"] or "-", it["kind"], short_name(it["company"])))
        print("      %s  %s" % (it["detail"][:110], it["link"]))
    if not shown:
        print("  nothing in the window.")
    for kind, ts in newest.items():
        stale = ts and (now - datetime.datetime.fromisoformat(ts)).days > 7
        print("note: the %s feed's newest item is %s%s" % (kind, ts or "unknown",
                                                          " (STALE: check nseindia.com for newer filings)"
                                                          if stale else ""))
    print("A promoter or insider trade is disclosed after the fact: it is a lead, not a signal. "
          "Not financial advice.")
    return 0 if shown else 1


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Bulk/block deals, FII/DII flows and insider filings (trader-flows).")
    sub = ap.add_subparsers(dest="cmd")

    def common(p):
        p.add_argument("--offline", metavar="DIR", help="read saved files instead of the network")
        p.add_argument("--now", help='pretend it is this IST, e.g. "2026-10-30 18:00"')
        p.add_argument("--json", action="store_true")

    p = sub.add_parser("deals", help="NSE bulk and block deals, last session")
    common(p)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--symbols", help="comma-separated NSE symbols")
    g.add_argument("--watchlist", metavar="FILE", help="trader/watchlist.json")
    p.add_argument("--kind", choices=["all", "bulk", "block"], default="all")
    p.add_argument("--min-cr", type=float, default=0.0, help="only deals worth at least this many Rs crore")
    p.add_argument("--show", type=int, default=30)
    p = sub.add_parser("fii", help="FPI cash flow + FII/DII/Pro/Client derivatives positioning")
    common(p)
    p.add_argument("--days", type=int, default=5, help="sessions of positioning (5)")
    p = sub.add_parser("sast", help="Regulation 29 and insider-trading filings")
    common(p)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--symbols", help="comma-separated NSE symbols")
    g.add_argument("--watchlist", metavar="FILE", help="trader/watchlist.json")
    p.add_argument("--universe", default="trader/universe.txt", help="SYMBOL|Name file, for company names")
    p.add_argument("--hours", type=float, default=72)
    p.add_argument("--show", type=int, default=30)
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 1
    f = Fetcher(a.offline)
    try:
        return {"deals": cmd_deals, "fii": cmd_fii, "sast": cmd_sast}[a.cmd](a, f)
    except FlowsError as e:
        print("flows.py: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
