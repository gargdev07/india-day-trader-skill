#!/usr/bin/env python3
"""Earnings reader for trader-analyst. Standard library only.

Reads a company's quarterly results (as filed with the exchanges under SEBI's
LODR rules) from its public Screener.in page and lays out what changed,
quarter by quarter: sales, operating profit and margin, net profit, EPS, and
growth against the previous quarter and the same quarter a year earlier.

    python3 facts.py RELIANCE
    python3 facts.py RELIANCE TCS --quarters 8
    python3 facts.py HDFCBANK --standalone
    python3 facts.py RELIANCE --json
    python3 facts.py RELIANCE TCS INFY --metrics trader/metrics.json

Source, one request per company:
  https://www.screener.in/company/<SYMBOL>/consolidated/   (default)
  https://www.screener.in/company/<SYMBOL>/                (--standalone)
  The "Quarterly Results" table, figures in Rs crore (1 crore = 10 million).
  A company that publishes no consolidated accounts falls back to standalone,
  and the tool says so. Screener's robots.txt allows these pages; the tool
  makes one polite request per company.

How the numbers are read:
  - The columns are Screener's quarter ends (Sep 2026, Jun 2026, ...).
  - Sales is "Sales" (or "Revenue" for banks and NBFCs). Operating profit is
    "Operating Profit" (or "Financing Profit" for lenders), with its margin.
  - YoY compares a quarter with the one four columns earlier; QoQ with the
    one before it. A missing column is left blank, never guessed.
  - Indian results seasons: Q1 (Apr-Jun) results come in July-August, Q2 in
    October-November, Q3 in January-February, Q4 (with the full year) in
    April-May. Watch NSE's board-meeting announcements (trader-news) for dates.

--metrics FILE merges one row per ticker into a JSON file (TTM sales, net
profit and EPS, margins, YoY growth). Offline: --offline DIR reads
screener-<SYMBOL>.html (and screener-<SYMBOL>-standalone.html) from DIR.

Numbers only: this tool never says whether a stock is a buy.
"""

import argparse
import datetime as _dt
import html.parser
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

if hasattr(sys.stdout, "reconfigure"):  # the rupee sign on a Windows console
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "https://www.screener.in/company/%s/%s"
UA = "Mozilla/5.0 (compatible; india-day-trader-skill/1.0)"
PAUSE = 1.0  # seconds between companies: Screener is a small site, be polite
ROWS = {  # our key: Screener row labels, first match wins
    "sales": ("Sales", "Revenue"),
    "expenses": ("Expenses",),
    "op_profit": ("Operating Profit", "Financing Profit"),
    "opm": ("OPM %", "Financing Margin %"),
    "other_income": ("Other Income",),
    "interest": ("Interest",),
    "depreciation": ("Depreciation",),
    "pbt": ("Profit before tax",),
    "tax_pct": ("Tax %",),
    "net_profit": ("Net Profit",),
    "eps": ("EPS in Rs",),
}
MONTHS = {m: i for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
                                      "Oct", "Nov", "Dec"), 1)}


class FactsError(Exception):
    pass


# ---------------------------------------------------------------- fetching

def fetch(sym, standalone=False, offline=None):
    """-> (html text, url). Raises FactsError."""
    s = urllib.parse.quote(sym.upper(), safe="-")
    url = BASE % (s, "" if standalone else "consolidated/")
    if offline:
        path = os.path.join(offline, "screener-%s%s.html" % (sym.upper(), "-standalone" if standalone else ""))
        if not os.path.isfile(path):
            raise FactsError("offline: no file %s" % path)
        with open(path, encoding="utf-8") as fh:
            return fh.read(), url
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", "replace"), url
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise FactsError("Screener has no page for %s (check the NSE symbol)" % sym)
        raise FactsError("Screener answered HTTP %d for %s" % (e.code, sym))
    except (urllib.error.URLError, OSError) as e:
        raise FactsError("could not reach screener.in: %s" % getattr(e, "reason", e))


# ---------------------------------------------------------------- parsing

class _Section(html.parser.HTMLParser):
    """Collects the rows of the first <table> inside the element with id=<section>,
    and the page's <h1> (the company name)."""

    def __init__(self, section):
        html.parser.HTMLParser.__init__(self, convert_charrefs=True)
        self.section = section
        self.depth = 0          # >0 while inside the section
        self.in_table = False
        self.done = False
        self.rows, self.row, self.cell = [], None, None
        self.name, self._h1 = None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1" and self.name is None:
            self._h1, self.name = True, ""
        if self.done:
            return
        if self.depth:
            self.depth += 1
        elif a.get("id") == self.section:
            self.depth = 1
            return
        if not self.depth:
            return
        if tag == "table" and not self.rows:
            self.in_table = True
        elif self.in_table and tag == "tr":
            self.row = []
        elif self.in_table and tag in ("td", "th") and self.row is not None:
            self.cell = ""

    def handle_endtag(self, tag):
        if tag == "h1":
            self._h1 = False
        if self.done or not self.depth:
            return
        if self.in_table and tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join(self.cell.split()))
            self.cell = None
        elif self.in_table and tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif self.in_table and tag == "table":
            self.in_table = False
            self.done = True
        self.depth -= 1

    def handle_data(self, data):
        if self._h1:
            self.name += data
        if self.cell is not None:
            self.cell += data


def _num(text):
    t = (text or "").replace(",", "").replace("%", "").strip()
    if t in ("", "-", "--"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def _quarter_end(label):
    """'Sep 2026' -> date(2026, 9, 30)."""
    m = re.match(r"^([A-Z][a-z]{2})\s+(\d{4})$", label.strip())
    if not m or m.group(1) not in MONTHS:
        return None
    y, mo = int(m.group(2)), MONTHS[m.group(1)]
    nxt = _dt.date(y + (mo == 12), mo % 12 + 1, 1)
    return nxt - _dt.timedelta(days=1)


def parse_quarters(text):
    """Screener company page -> {"name", "quarters": [{"label", "end", <ROWS keys>}...]} oldest first."""
    p = _Section("quarters")
    p.feed(text)
    name = " ".join((p.name or "").split()) or None
    if not p.rows:
        raise FactsError("no Quarterly Results table on the page")
    head = p.rows[0]
    labels = [h for h in head if _quarter_end(h)]
    first = len(head) - len(labels)
    if not labels:
        raise FactsError("the Quarterly Results table has no quarter columns")
    quarters = [{"label": l, "end": _quarter_end(l).isoformat()} for l in labels]
    found = {}
    for row in p.rows[1:]:
        if not row:
            continue
        label = row[0].replace("\xa0", " ").rstrip("+ ").strip()
        for key, names in ROWS.items():
            if key not in found and label in names:
                found[key] = label
                vals = row[first:first + len(labels)] if len(row) >= first + len(labels) else row[1:]
                for q, v in zip(quarters, vals):
                    q[key] = _num(v)
    if "sales" not in found or "net_profit" not in found:
        raise FactsError("the Quarterly Results table has no sales or net profit row")
    for q in quarters:
        if q.get("opm") is None and q.get("op_profit") is not None and q.get("sales"):
            q["opm"] = round(q["op_profit"] / q["sales"] * 100, 1)
        q["net_margin"] = round(q["net_profit"] / q["sales"] * 100, 1) \
            if q.get("net_profit") is not None and q.get("sales") else None
    return {"name": name, "rows": found, "quarters": quarters}


# ---------------------------------------------------------------- analysis

def pct(a, b):
    if a is None or b is None or b == 0:
        return None
    return round((a / b - 1) * 100 if b > 0 else (a - b) / abs(b) * 100, 1)


def analyse(parsed, quarters=6):
    qs = parsed["quarters"]
    for i, q in enumerate(qs):
        prev = qs[i - 1] if i >= 1 else {}
        year = qs[i - 4] if i >= 4 else {}
        for k in ("sales", "net_profit", "eps", "op_profit"):
            q[k + "_qoq"] = pct(q.get(k), prev.get(k))
            q[k + "_yoy"] = pct(q.get(k), year.get(k))
    last4 = qs[-4:]

    def ttm(k):
        vals = [q.get(k) for q in last4]
        return round(sum(vals), 2) if len(vals) == 4 and None not in vals else None
    return {"name": parsed["name"], "quarters": qs[-quarters:], "latest": qs[-1],
            "lender": parsed["rows"].get("op_profit") == "Financing Profit",
            "ttm": {"sales": ttm("sales"), "net_profit": ttm("net_profit"), "eps": ttm("eps")}}


def changes(result):
    """Plain sentences on what moved in the latest quarter."""
    q = result["latest"]
    out = []

    def say(key, what):
        y, p = q.get(key + "_yoy"), q.get(key + "_qoq")
        if y is None and p is None:
            return
        bits = []
        if y is not None:
            bits.append("%+.1f%% vs %s" % (y, "the same quarter last year"))
        if p is not None:
            bits.append("%+.1f%% vs the quarter before" % p)
        out.append("%s %s." % (what, ", ".join(bits)))
    say("sales", "Sales")
    say("op_profit", "Operating profit")
    say("net_profit", "Net profit")
    say("eps", "EPS")
    qs = result["quarters"]
    if len(qs) >= 5 and q.get("opm") is not None and qs[-5].get("opm") is not None:
        d = q["opm"] - qs[-5]["opm"]
        if abs(d) >= 1:
            out.append("Operating margin %s %.1f points year on year (%.1f%% to %.1f%%)."
                       % ("widened" if d > 0 else "narrowed", abs(d), qs[-5]["opm"], q["opm"]))
    if q.get("net_profit") is not None and q["net_profit"] < 0:
        out.append("The quarter was a loss.")
    if result.get("lender"):
        out.append("A lender: sales is interest earned, \"op profit\" is Screener's financing profit (after "
                   "interest paid and provisions, often negative) and other income is mostly fees. Read net "
                   "profit, and NII / asset quality in the filing.")
    elif q.get("other_income") and q.get("pbt") and q["pbt"] > 0 and q["other_income"] / q["pbt"] >= 0.25:
        out.append("Other income is %.0f%% of profit before tax: check what it is before reading the profit "
                   "as operating." % (q["other_income"] / q["pbt"] * 100))
    return out


# ---------------------------------------------------------------- output

def _cr(v):
    return "-" if v is None else "{:,.0f}".format(v) if abs(v) >= 100 else "{:,.1f}".format(v)


def _pc(v):
    return "-" if v is None else "%+.1f%%" % v


def render(sym, result, url, basis):
    out = ["%s (%s), %s results. Rs crore except EPS (Rs). Source: Screener.in, %s"
           % (result["name"] or sym, sym, basis, url)]
    out.append("%-9s %10s %8s %10s %6s %10s %8s %8s" % ("quarter", "sales", "yoy", "op profit", "OPM",
                                                       "net profit", "yoy", "EPS"))
    for q in result["quarters"]:
        out.append("%-9s %10s %8s %10s %6s %10s %8s %8s" % (
            q["label"], _cr(q.get("sales")), _pc(q.get("sales_yoy")), _cr(q.get("op_profit")),
            "-" if q.get("opm") is None else "%.0f%%" % q["opm"], _cr(q.get("net_profit")),
            _pc(q.get("net_profit_yoy")), "-" if q.get("eps") is None else "%.2f" % q["eps"]))
    t = result["ttm"]
    if t["sales"] is not None:
        out.append("Last four quarters: sales Rs %s cr, net profit Rs %s cr, EPS Rs %s."
                   % (_cr(t["sales"]), _cr(t["net_profit"]), "-" if t["eps"] is None else "%.2f" % t["eps"]))
    out.append("Latest quarter (%s):" % result["latest"]["label"])
    for line in changes(result) or ["no comparison quarters on the page."]:
        out.append("  " + line)
    return "\n".join(out)


def metrics_row(sym, result, basis):
    q, t = result["latest"], result["ttm"]
    return {"ticker": sym, "name": result["name"], "basis": basis, "period_end": q["end"],
            "sales_ttm_cr": t["sales"], "net_profit_ttm_cr": t["net_profit"], "eps_ttm": t["eps"],
            "sales_growth_yoy": q.get("sales_yoy"), "net_profit_growth_yoy": q.get("net_profit_yoy"),
            "eps_growth_yoy": q.get("eps_yoy"), "operating_margin": q.get("opm"),
            "net_margin": q.get("net_margin"), "source": "Screener.in quarterly results"}


def one(sym, a):
    """-> (result, url, basis). Consolidated first, standalone when there is none."""
    basis = "standalone" if a.standalone else "consolidated"
    text, url = fetch(sym, a.standalone, a.offline)
    try:
        parsed = parse_quarters(text)
    except FactsError:
        if a.standalone:
            raise
        text, url = fetch(sym, True, a.offline)
        parsed, basis = parse_quarters(text), "standalone (no consolidated figures)"
    return analyse(parsed, a.quarters), url, basis


def main(argv=None):
    ap = argparse.ArgumentParser(description="Quarterly results from Screener.in (trader-analyst).")
    ap.add_argument("tickers", nargs="+", help="NSE symbols, e.g. RELIANCE TCS")
    ap.add_argument("--quarters", type=int, default=6)
    ap.add_argument("--standalone", action="store_true", help="standalone instead of consolidated figures")
    ap.add_argument("--metrics", metavar="FILE", help="merge a row per ticker into this JSON")
    ap.add_argument("--offline", metavar="DIR")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    results, rows, failed = {}, [], 0
    for i, sym in enumerate(t.upper() for t in a.tickers):
        if i and not a.offline:
            time.sleep(PAUSE)
        try:
            res, url, basis = one(sym, a)
        except FactsError as e:
            print("facts.py: %s: %s" % (sym, e), file=sys.stderr)
            failed += 1
            continue
        results[sym] = dict(res, url=url, basis=basis, changes=changes(res))
        rows.append(metrics_row(sym, res, basis))
        if not a.json:
            print(render(sym, res, url, basis))
            print()
    if a.json:
        print(json.dumps(results, indent=2, default=str))
    elif results:
        print("Numbers as Screener shows them; the filing on nseindia.com is the record. Not financial advice.")
    if a.metrics and rows:
        doc = {}
        if os.path.isfile(a.metrics):
            with open(a.metrics, encoding="utf-8") as fh:
                doc = json.load(fh)
        keep = [c for c in doc.get("companies", []) if c.get("ticker") not in {r["ticker"] for r in rows}]
        doc = {"as_of": _dt.date.today().isoformat(), "companies": keep + rows}
        d = os.path.dirname(a.metrics)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.metrics, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")
    return 0 if results and not failed else 1


if __name__ == "__main__":
    sys.exit(main())
