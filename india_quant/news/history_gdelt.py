"""Historical news for research: the GDELT 1.0 daily Global Knowledge Graph (GKG), filtered to NSE-listed companies and
the two Indian market regulators.

Why GDELT: it is the only openly licensed, timestamped, multi-year archive of Indian business news reachable without
a purchase. GDELT's data are free for any use with attribution (gdeltproject.org/about.html). Exchange and regulator
archives were tried and are not usable: NSE and BSE archives sit behind internal website APIs, and RBI and SEBI
refuse automated requests (docs/NEWS_SOURCE_AUDIT.md). Licensed archives need the user's approval to purchase.

What one record is: one news article GDELT processed on day D (UTC) that names an NSE-listed company (exact
normalised name, the same resolver as the live engine) or RBI / SEBI. It keeps the article URL, the source domain,
GDELT's day, the organisations and themes, and the tone. No headline text exists in GKG 1.0, and none is invented.

Availability (no look-ahead): GDELT publishes day D's file on the morning of D+1, US Eastern time, which is the
afternoon of D+1 in India. A record dated D is therefore treated as AVAILABLE from D+2 00:00 IST, so a decision on
date E may use files dated E-2 and earlier only. This is deliberately conservative.

Known limits (reported, never hidden):
  * entity names are matched against TODAY's list of listed companies: a company delisted or renamed since may be
    missed, or a reused name mis-mapped; matching is exact, so many mentions are missed rather than guessed
  * GDELT's coverage of Indian outlets changes over time (counted per year in the manifest)
  * an article is news ABOUT a company, not a filing BY it: category labels come from GDELT themes, not from the
    exchange
"""

import datetime as _dt
import hashlib
import io
import json
import os
import time
import urllib.request
import zipfile
from pathlib import Path

URL = "https://data.gdeltproject.org/gkg/%s.gkg.csv.zip"
UA = "india-quant-research/1.0 (personal research; sequential, low rate)"
REGULATORS = {"reserve bank of india": "RBI", "reserve bank": "RBI", "rbi": "RBI",
              "securities and exchange board of india": "SEBI", "securities and exchange board": "SEBI", "sebi": "SEBI"}
# Indian business and general outlets (GKG source domains). An article counts only when its source is one of these or
# an .in domain: wire stories about a foreign parent (Pfizer Inc.) must not map to its Indian listing.
INDIAN_OUTLETS = {"indiatimes.com", "ptinews.com", "thehindu.com", "indianexpress.com", "hindustantimes.com",
                  "india.com", "telegraphindia.com", "moneycontrol.com", "news18.com", "financialexpress.com",
                  "thehindubusinessline.com", "ndtv.com", "ndtvprofit.com", "firstpost.com", "dnaindia.com",
                  "outlookindia.com", "newindianexpress.com", "livemint.com", "business-standard.com",
                  "deccanherald.com", "tribuneindia.com", "zeebiz.com", "zeenews.com", "rediff.com", "theprint.in",
                  "businesstoday.in", "freepressjournal.in", "aninews.in", "theweek.in", "dailyexcelsior.com",
                  "newkerala.com", "webindia123.com", "siasat.com", "orissapost.com", "cnbctv18.com", "indiatoday.in",
                  "thequint.com", "scroll.in", "thestatesman.com", "millenniumpost.in", "bqprime.com",
                  "economictimes.com", "vccircle.com", "inc42.com", "entrackr.com", "medianama.com", "yourstory.com"}


def indian_source(sources):
    return any(s.endswith(".in") or s in INDIAN_OUTLETS for s in sources)
AVAILABLE_LAG_DAYS = 2
THEME_GROUPS = {               # GDELT theme prefixes -> research category (ablation groups)
    "earnings": ("ECON_EARNINGSREPORT",),
    "market_commentary": ("ECON_STOCKMARKET",),
    "deals": ("ECON_MERGER", "ECON_ACQUISITION", "ECON_IPO", "ECON_DEBT"),
    "legal_regulatory": ("ARREST", "CORRUPTION", "CRIME_", "FRAUD", "SANCTION", "ECON_BANKRUPTCY", "INVESTIGATION",
                         "SEIZE", "TRIAL", "LEGALIZE"),
    "management": ("RESIGNATION", "APPOINTMENT", "LEADER"),
    "monetary_policy": ("ECON_INTEREST_RATES", "ECON_CENTRALBANK", "ECON_INFLATION"),
}


def groups_of(themes):
    out = []
    for g, prefixes in THEME_GROUPS.items():
        if any(t.startswith(p) for t in themes for p in prefixes):
            out.append(g)
    return out or ["other"]


def parse_day(data, resolver):
    """GKG 1.0 day file bytes -> [record]. Columns: DATE NUMARTS COUNTS THEMES LOCATIONS PERSONS ORGANIZATIONS TONE
    CAMEOEVENTIDS SOURCES SOURCEURLS."""
    out = []
    z = zipfile.ZipFile(io.BytesIO(data))
    with z.open(z.namelist()[0]) as f:
        for n, raw in enumerate(io.TextIOWrapper(f, encoding="utf-8", errors="replace")):
            if n == 0 and raw.startswith("DATE"):
                continue
            x = raw.rstrip("\n").split("\t")
            if len(x) < 11 or not x[6]:
                continue
            # India context required: the article must place itself in India (GKG location country code IN).
            # Without it, news about a foreign parent (Pfizer Inc., Hyundai Motor) would map to its Indian listing.
            if "#IN#" not in x[4] or not indian_source([s for s in x[9].split(";") if s]):
                continue
            orgs = {o.strip().lower() for o in x[6].split(";") if o.strip()}
            syms, regs = set(), set()
            for o in orgs:
                if o in REGULATORS:
                    regs.add(REGULATORS[o])
                    continue
                # a one-word organisation ("wipro") counts only at 6+ letters: shorter single words are too often a
                # person or a common word in GDELT's organisation list
                if " " not in o and len(o) < 6:
                    continue
                st, c = resolver.resolve_company(o)
                if st == "resolved":
                    syms.update(c)
            if not syms and not regs:
                continue
            themes = [t for t in x[3].split(";") if t]
            tone = x[7].split(",")[0] if x[7] else ""
            out.append({"day": x[0], "symbols": sorted(syms), "regulators": sorted(regs), "groups": groups_of(themes),
                        "themes": themes[:25], "tone": float(tone) if tone else None, "articles": int(x[1] or 0),
                        "sources": x[9].split(";")[:5], "urls": x[10].split("<UDIV>")[:3]})
    return out


def fetch(day, opener=None, retries=3):
    url = URL % day.strftime("%Y%m%d")
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with (opener or urllib.request.urlopen)(req, timeout=180) as r:
                return r.read()
        except Exception as e:                                           # recorded by the caller after the retries
            err = e
            time.sleep(5 * (k + 1))
    raise err


def build(out_dir, start, end, resolver, log=print, opener=None):
    """Stream every day file in [start, end] (dates), keep the filtered records, discard the download.
    Resumable: a finished day is skipped. -> manifest dict."""
    out_dir = Path(out_dir)
    (out_dir / "days").mkdir(parents=True, exist_ok=True)
    man_path = out_dir / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else {"days": {}}
    man.update({"source": "GDELT 1.0 daily GKG (data.gdeltproject.org/gkg)", "licence":
                "GDELT: free for any use with attribution (The GDELT Project)", "available_lag_days": AVAILABLE_LAG_DAYS,
                "resolver_names": "NSE EQUITY_L.csv and Nifty 500 list as of 2026-11 (point-in-time names not available)"})
    d = start
    while d <= end:
        key = d.isoformat()
        if key in man["days"] and man["days"][key].get("state") in ("ok", "missing"):
            d += _dt.timedelta(days=1)
            continue
        t0 = time.time()
        try:
            data = fetch(d, opener)
            recs = parse_day(data, resolver)
            p = out_dir / "days" / ("%s.jsonl" % key)
            tmp = p.with_suffix(".tmp")
            tmp.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in recs), encoding="utf-8")
            os.replace(tmp, p)
            man["days"][key] = {"state": "ok", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                                "records": len(recs), "seconds": round(time.time() - t0, 1)}
        except Exception as e:
            code = getattr(e, "code", None)
            man["days"][key] = {"state": "missing" if code == 404 else "failed", "error": "%s: %s" % (type(e).__name__, e)}
        log("%s %s" % (key, man["days"][key].get("records", man["days"][key].get("error"))))
        tmp_m = man_path.with_suffix(".tmp")
        tmp_m.write_text(json.dumps(man, indent=0, sort_keys=True), encoding="utf-8")
        os.replace(tmp_m, man_path)                          # atomic: a reader never sees half a manifest
        d += _dt.timedelta(days=1)
    return man


def load(out_dir):
    """-> {day (date): [record]} for every finished day."""
    out = {}
    for p in sorted((Path(out_dir) / "days").glob("*.jsonl")):
        day = _dt.date.fromisoformat(p.stem)
        out[day] = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l]
    return out


def available_on(day):
    """The first date a record dated `day` may be used for a decision."""
    return day + _dt.timedelta(days=AVAILABLE_LAG_DAYS)


if __name__ == "__main__":
    import argparse
    import sys
    from .__main__ import resolver as _resolver
    ap = argparse.ArgumentParser(prog="python -m india_quant.news.history_gdelt")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[2].parent / "news_history" / "gdelt_gkg1"))
    ap.add_argument("--start", default="2020-06-01")
    ap.add_argument("--end", default="2025-10-31")
    a = ap.parse_args()
    m = build(a.out, _dt.date.fromisoformat(a.start), _dt.date.fromisoformat(a.end), _resolver())
    ok = sum(1 for v in m["days"].values() if v["state"] == "ok")
    print("days ok %d of %d" % (ok, len(m["days"])))
    sys.exit(0)
