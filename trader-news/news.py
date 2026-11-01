#!/usr/bin/env python3
"""News monitor for trader-news. Standard library only.

Watches headlines and NSE exchange filings for the stocks you watch or hold
and prints only what is new since the last check, newest first, with how far
each stock has moved today and a flag on anything that touches your tickers.

    python3 news.py                                  # watchlist + plan + portfolio tickers
    python3 news.py --tickers RELIANCE TCS M&M
    python3 news.py --tickers RELIANCE --all --hours 72   # everything in 3 days, seen or not
    python3 news.py --no-filings                     # headlines only
    python3 news.py --no-moves                       # skip the price line per ticker

Your tickers, when --tickers is not given: every hit in trader/watchlist.json
(trader-scanner), the symbol in trader/plan.json (trader-exit) and the
positions in trader/portfolio.json.

Company names come from trader/universe.txt (trader-scanner universe), else
from Yahoo's chart (longName). Headlines and filings are matched by name, so
a ticker without a name gets no headlines.

Sources:
  - Google News RSS, India edition, one request per ticker, searching the
    company's name over the last two days:
    https://news.google.com/rss/search?q="<NAME>"+when:2d&hl=en-IN&gl=IN&ceid=IN:en
    (Google allows the feed for personal, non-commercial reading.)
  - NSE's corporate announcements RSS, one request for all tickers: every
    filing a listed company makes with the exchange (results, board meeting
    outcomes, acquisitions, resignations, credit ratings, ...):
    https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml
    The feed holds only the latest announcements: run it during the day.
  - The move: Yahoo Finance's chart endpoint (unofficial, can lag), the last
    price against yesterday's close:
    https://query2.finance.yahoo.com/v8/finance/chart/<TICKER>.NS?range=1d&interval=5m

Times print in IST (UTC+05:30). State: trader/state/news.json remembers
what you have seen (30 days), so an item shows once. Offline: --offline DIR
reads gnews-<TICKER>.xml, nse-announcements.xml and chart-<TICKER>.json
from DIR. The tests use it.

Headlines are leads, not facts: open the story before acting, and treat
nothing here as advice.
"""

import argparse
import datetime as _dt
import email.utils
import gzip
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):  # the rupee sign on a Windows console
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GNEWS = "https://news.google.com/rss/search?q=%s&hl=en-IN&gl=IN&ceid=IN:en"
NSE_ANN = "https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml"
NSE_BOARD = "https://nsearchives.nseindia.com/content/RSS/Board_Meetings.xml"
NSE_DEALS = "https://nsearchives.nseindia.com/content/equities/%s.csv"  # bulk / block, last session
DEAL_CR = 10.0  # a bulk or block deal this big (Rs crore) makes the gate say CAUTION
# publishers whose headlines the gate trusts (Google News <source> names, matched loosely);
# "trusted_sources" in trader/config.json replaces the list. NSE's own filings always count.
TRUSTED = ("Reuters", "Bloomberg", "PTI", "Press Trust of India", "The Economic Times", "Economic Times",
           "ETMarkets", "ET Now", "Mint", "Livemint", "Business Standard", "BusinessLine",
           "The Hindu BusinessLine", "The Hindu", "Financial Express", "Moneycontrol", "CNBC TV18",
           "CNBCTV18", "NDTV Profit", "BQ Prime", "Hindustan Times", "Times of India", "The Times of India")
# what blocks a day trade outright, when a trusted source or an NSE filing says it
RED_FLAGS = re.compile(
    r"\bSEBI\b.{0,40}\b(order|ban|bars?|penalt|show[- ]cause|probe|interim)|\bfraud\b|\bdefault(s|ed)?\b"
    r"|\binsolven|\bNCLT\b|\braid|\bsearch(es)? (at|by)\b|\bEnforcement Directorate\b|\bED (raid|probe|notice)"
    r"|\bASM\b|\bGSM\b|\bsuspen(d|sion)|\bdelist|\bauditor resign|\b(CEO|CFO|MD|managing director) resign"
    r"|\bdowngrade[sd]? (by|to)\b.{0,30}\b(CRISIL|ICRA|CARE|India Ratings|Moody|S&P|Fitch)"
    r"|\bpledge(d)? (shares )?invoked|\bforensic audit|\bwilful defaulter", re.I)
CHART = "https://%s.finance.yahoo.com/v8/finance/chart/%s?range=1d&interval=5m"
BROWSER_UA = "Mozilla/5.0 (compatible; india-day-trader-skill/1.0)"
KEEP_DAYS = 30
MOVE_PCT = 3.0  # a stock this far from yesterday's close is flagged as moving

# NSE announcement subjects that can move a stock the same day
IMPORTANT_SUBJECTS = re.compile(
    r"financial result|outcome of board meeting|acquisition|amalgamation|merger|scheme of arrangement"
    r"|resignation|cessation|change in (?:management|director|auditor)|credit rating|default|insolvency"
    r"|fraud|search|raid|order|penalty|buy ?back|bonus|split|dividend|fund raising|preferential issue"
    r"|qualified institutions placement|delisting|suspension", re.I)
KEYWORDS = [
    ("earnings", r"\bearnings\b|\bresults?\b|\bQ[1-4]\b|\bprofit\b|\brevenue\b|\bguidance\b|\bEBITDA\b"),
    ("analyst", r"\bupgrade[sd]?\b|\bdowngrade[sd]?\b|\btarget price\b|price target|\bbuy call\b|\bsell call\b"
                r"|\boutperform\b|\bunderperform\b|\boverweight\b|\bunderweight\b"),
    ("legal", r"\bSEBI\b.*\b(order|probe|penalty|notice)|\bprobe\b|\binvestigation\b|\bED\b|\braid\b"
              r"|\bcourt\b|\bNCLT\b|\bCCI\b|\btribunal\b"),
    ("deal", r"\bacqui(?:re|res|red|sition)\b|\bmerger\b|\bdemerger\b|\bstake\b|\btakeover\b|\bdeal\b|\border win\b"
             r"|\bbags\b|\bwins order\b"),
    ("capital", r"\bdividend\b|\bbuy ?back\b|\bbonus\b|\bstock split\b|\bQIP\b|\brights issue\b|\bOFS\b"
                r"|\bblock deal\b|\bpromoter\b.*\b(stake|pledge)"),
    ("people", r"\bCEO\b|\bCFO\b|\bMD\b|\bresign|\bsteps down\b|\bappoint"),
    ("risk", r"\brecall\b|\binsolven|\bdefault\b|\bdelist|\bhack|\bbreach\b|\boutage\b|\bfire\b|\bpledge\b"),
    ("halt", r"\bupper circuit\b|\blower circuit\b|\bcircuit\b|\bsuspen|\bASM\b|\bGSM\b"),
    ("regulatory", r"\bSEBI\b|\bRBI\b|\bUSFDA\b|\bFDA\b|\bapproval\b|\blicen[cs]e\b|\bDGCA\b|\bTRAI\b"),
    ("macro", r"\bRBI\b|\brepo rate\b|\bMPC\b|\bCPI\b|\binflation\b|\bGDP\b|\bbudget\b|\bFII\b|\bFPI\b"
              r"|\brupee\b|\bcrude\b|\btariffs?\b|\bGST\b"),
]
NAME_TAIL = re.compile(r"\s+(limited|ltd\.?|ltd|incorporated|inc\.?|corporation|corp\.?|company)$", re.I)


class NewsError(Exception):
    pass


# ---------------------------------------------------------------- time

IST_HOURS = 5.5  # Asia/Kolkata, UTC+05:30 all year


def to_ist(utc):
    """Aware or naive UTC -> naive India wall-clock time."""
    if utc.tzinfo is not None:
        utc = utc.astimezone(_dt.timezone.utc)
    return utc.replace(tzinfo=None) + _dt.timedelta(hours=IST_HOURS)


# ---------------------------------------------------------------- inputs

def load_json(path):
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def watch_from_files(portfolio="trader/portfolio.json", watchlist="trader/watchlist.json",
                     plan="trader/plan.json"):
    """{ticker: name or None}: the scanner's hits, the planned trade and your holdings."""
    out = {}
    wl = load_json(watchlist) or {}
    for h in wl.get("hits", []):
        sym = h.get("symbol") or h.get("ticker")
        if sym:
            out[sym.upper()] = h.get("name")
    pl = load_json(plan) or {}
    if pl.get("symbol"):
        out.setdefault(pl["symbol"].upper(), pl.get("name"))
    pf = load_json(portfolio) or {}
    for p in pf.get("positions", []):
        sym = p.get("ticker") or p.get("symbol")
        if sym:
            out[sym.upper()] = p.get("name") or out.get(sym.upper())
    return out


def names_from_universe(path="trader/universe.txt"):
    """{SYMBOL: company name} from trader-scanner's universe file (SYMBOL|Name a line)."""
    out = {}
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            for ln in fh:
                if "|" in ln:
                    sym, name = ln.rstrip("\n").split("|", 1)
                    out[sym.strip().upper()] = name.strip()
    return out


def short_name(name):
    """'Reliance Industries Limited' -> 'Reliance Industries' (what headlines say)."""
    n = " ".join((name or "").split())
    while NAME_TAIL.search(n):
        n = NAME_TAIL.sub("", n)
    return n.strip(" ,.")


def norm_name(name):
    return re.sub(r"[^a-z0-9&]+", " ", short_name(name).lower()).strip()


# ---------------------------------------------------------------- fetching

class Fetcher(object):
    def __init__(self, offline=None, pause=0.3):
        self.offline = offline
        self.pause = pause
        self._last = 0.0

    def get(self, url, name):
        if self.offline:
            path = os.path.join(self.offline, name)
            if not os.path.isfile(path):
                raise NewsError("offline: no file %s" % path)
            with open(path, "rb") as fh:
                return fh.read()
        gap = time.time() - self._last
        if gap < self.pause:
            time.sleep(self.pause - gap)
        self._last = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip":
                    data = gzip.decompress(data)
                return data
        except urllib.error.HTTPError as exc:
            raise NewsError("HTTP %s for %s" % (exc.code, url.split("?")[0]))
        except urllib.error.URLError as exc:
            raise NewsError("could not reach %s: %s" % (url.split("?")[0], exc.reason))


def yahoo_symbol(ticker):
    """NSE symbol -> Yahoo's, unquoted: RELIANCE -> RELIANCE.NS, M&M -> M&M.NS.
    An index (^NSEI) or a symbol that already ends in .NS / .BO passes through."""
    s = ticker.upper()
    return s if s.startswith("^") or s.endswith((".NS", ".BO")) else s + ".NS"


def gnews_url(name, days=2):
    return GNEWS % urllib.parse.quote_plus('"%s" (share OR shares OR stock OR results OR NSE) when:%dd'
                                           % (short_name(name), days))


# ---------------------------------------------------------------- parsing

def _text(el, name):
    c = el.find(name)
    return (c.text or "").strip() if c is not None else ""


def parse_time(value):
    """RFC 822 (RSS) or ISO 8601 -> aware UTC datetime, or None."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        d = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        d = None
    if d is None:
        try:
            d = _dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=_dt.timezone.utc)
    return d.astimezone(_dt.timezone.utc)


def parse_nse_time(value):
    """NSE's '01-Nov-2026 14:29:46' (IST, no zone) -> aware UTC datetime, or None."""
    try:
        local = _dt.datetime.strptime((value or "").strip(), "%d-%b-%Y %H:%M:%S")
    except ValueError:
        return parse_time(value)
    return (local - _dt.timedelta(hours=IST_HOURS)).replace(tzinfo=_dt.timezone.utc)


def _xml(data, what):
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise NewsError("%s is not valid XML: %s" % (what, exc))


def parse_gnews(data, ticker):
    """Google News RSS -> items. A title ends ' - Publisher'; the publisher is kept apart."""
    out = []
    for it in _xml(data, "Google News for %s" % ticker).iter("item"):
        title = _text(it, "title")
        publisher = _text(it, "source")
        if publisher and title.endswith(" - " + publisher):
            title = title[:-len(publisher) - 3]
        link = _text(it, "link")
        out.append({"id": "gn:" + (_text(it, "guid") or link), "source": publisher or "Google News",
                    "kind": "headline", "ticker": ticker, "title": title, "summary": "",
                    "link": link, "time": parse_time(_text(it, "pubDate"))})
    return out


def parse_nse_announcements(data, names):
    """NSE announcements RSS -> items for the companies in `names` ({ticker: name})."""
    wanted = {norm_name(n): t for t, n in names.items() if n}
    out = []
    for it in _xml(data, "NSE announcements").iter("item"):
        company = _text(it, "title")
        t = wanted.get(norm_name(company))
        if not t:
            continue
        desc = _text(it, "description")
        subject = desc.split("|SUBJECT:", 1)[1].strip() if "|SUBJECT:" in desc else ""
        body = desc.split("|SUBJECT:", 1)[0].strip()
        link = _text(it, "link")
        title = "%s: %s" % (short_name(company), subject or body[:120])
        out.append({"id": "nse:" + link, "source": "NSE filing", "kind": "filing", "subject": subject,
                    "ticker": t, "title": title, "summary": body, "link": link,
                    "important": bool(IMPORTANT_SUBJECTS.search(subject + " " + body)),
                    "time": parse_nse_time(_text(it, "pubDate"))})
    return out


def parse_chart(data, ticker):
    """Yahoo chart JSON -> {"ticker", "name", "price", "prev_close", "pct", "time"} or raise."""
    try:
        doc = json.loads(data.decode("utf-8") if isinstance(data, bytes) else data)
        meta = doc["chart"]["result"][0]["meta"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise NewsError("chart for %s is not usable" % ticker)
    price = meta.get("regularMarketPrice")
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    if not price or not prev:
        raise NewsError("chart for %s has no price" % ticker)
    when = meta.get("regularMarketTime")
    return {"ticker": ticker, "name": meta.get("longName") or meta.get("shortName"),
            "price": round(float(price), 2), "prev_close": round(float(prev), 2),
            "pct": round((float(price) / float(prev) - 1) * 100, 2),
            "time": _dt.datetime.fromtimestamp(when, _dt.timezone.utc) if when else None}


def collect_moves(fetcher, watch, errors=None):
    errors = [] if errors is None else errors
    out = []
    for t in sorted(watch):
        name = "chart-%s.json" % t
        ysym = urllib.parse.quote(yahoo_symbol(t), safe=".-")
        try:
            try:
                data = fetcher.get(CHART % ("query2", ysym), name)
            except NewsError as exc:
                if fetcher.offline or not re.search(r"HTTP (429|5\d\d)", str(exc)):
                    raise
                data = fetcher.get(CHART % ("query1", ysym), name)
            out.append(parse_chart(data, t))
        except NewsError as exc:
            if not (fetcher.offline and "no file" in str(exc)):
                errors.append("price for %s: %s" % (t, exc))
    return out


def mention_patterns(watch):
    pats = {}
    for t, name in watch.items():
        alts = [r"\(%s\)" % re.escape(t), r"\b(?:NSE|BSE)\s*:\s*%s\b" % re.escape(t)]
        sn = short_name(name)
        if sn and len(sn) >= 4:
            alts.append(r"\b%s\b" % re.escape(sn).replace(r"\ ", r"[\s-]"))
        pats[t] = re.compile("|".join(alts), re.I)
    return pats


def tag(items, watch):
    """Which of your tickers each item touches, and why it matters."""
    pats = mention_patterns(watch)
    for it in items:
        hay = "%s %s" % (it["title"], it.get("summary") or "")
        touches = {it["ticker"]} if it["ticker"] in watch else set()
        for t, rx in pats.items():
            if rx.search(hay):
                touches.add(t)
        it["touches"] = sorted(touches)
        it["tags"] = [label for label, rx in KEYWORDS if re.search(rx, hay, re.I)]
        if it["kind"] == "filing" and re.search(r"financial result", it.get("subject", ""), re.I) \
                and "earnings" not in it["tags"]:
            it["tags"].insert(0, "earnings")
    return items


def dedupe(items):
    """One item per story: same id, or same link, or same title the same day."""
    seen, out = {}, []
    for it in items:
        keys = [it["id"], it["link"],
                "%s|%s" % (re.sub(r"\W+", " ", it["title"].lower()).strip(),
                           it["time"].date() if it["time"] else "")]
        hit = next((seen[k] for k in keys if k and k in seen), None)
        if hit is not None:
            for t in it.get("touches", []):
                if t not in hit["touches"]:
                    hit["touches"].append(t)
            hit["touches"].sort()
            continue
        for k in keys:
            if k:
                seen[k] = it
        out.append(it)
    return out


def fingerprint(it):
    return hashlib.sha1(it["id"].encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- the check

def trusted_source(name, trusted=TRUSTED):
    n = (name or "").lower().replace(".com", "").replace("-", " ").strip()
    return bool(n) and any(t.lower().replace("-", " ") in n for t in trusted)


def parse_board_meetings(data, names):
    """NSE board-meetings RSS -> {ticker: [(meeting date, purpose)]} for the companies in `names`."""
    wanted = {norm_name(n): t for t, n in names.items() if n}
    out = {}
    for it in _xml(data, "NSE board meetings").iter("item"):
        t = wanted.get(norm_name(_text(it, "title")))
        if not t:
            continue
        desc = _text(it, "description")
        m = re.search(r"Meeting Date:\s*(\d{2}-[A-Za-z]{3}-\d{4})", desc)
        if not m:
            continue
        day = _dt.datetime.strptime(m.group(1), "%d-%b-%Y").date()
        out.setdefault(t, []).append((day, desc.split("|Meeting Date")[0].strip()))
    return out


def parse_deals(text, kind):
    """NSE bulk.csv / block.csv -> [{symbol, client, side, qty, price, value_cr}]."""
    import csv
    import io
    rows = list(csv.reader(io.StringIO((text or "").lstrip("\ufeff"))))
    if len(rows) < 2:
        return []
    hdr = [h.strip().lower() for h in rows[0]]
    ix = lambda w: next(i for i, h in enumerate(hdr) if w in h)
    try:
        si, ci, bi, qi, pi = ix("symbol"), ix("client"), ix("buy"), ix("quantity"), ix("price")
    except StopIteration:
        return []
    out = []
    for r in rows[1:]:
        try:
            q, px = float(r[qi].replace(",", "")), float(r[pi].replace(",", ""))
        except (ValueError, IndexError):
            continue
        out.append({"kind": kind, "symbol": r[si].strip().upper(), "client": " ".join(r[ci].split()),
                    "side": r[bi].strip().upper(), "qty": int(q), "price": px, "value_cr": q * px / 1e7})
    return out


def gate(watch, items, moves, meetings, now, hours=48, move_pct=MOVE_PCT, trusted=TRUSTED, deals=()):
    """Per ticker: CLEAR, CAUTION or BLOCK, from trusted sources only.
    BLOCK: a red flag (SEBI order, fraud, default, insolvency, raid, ASM / GSM, suspension, a key
    resignation, a rating downgrade) from a trusted publisher or an NSE filing, or a board meeting on
    results today or the next day. CAUTION: an important NSE filing, results, a deal or a management
    change in trusted news, a board meeting within 3 days, or a move of move_pct with no trusted story
    behind it. CLEAR: none of those. CLEAR is not a reason to trade; it only means no trusted source
    raised a flag."""
    today = to_ist(now).date()
    cutoff = now - _dt.timedelta(hours=hours)
    out = {}
    for t in sorted(watch):
        mine = [i for i in items if t in i.get("touches", [i["ticker"]]) and
                (i["time"] is None or i["time"] >= cutoff)]
        trusted_items = [i for i in mine if i["kind"] == "filing" or trusted_source(i["source"], trusted)]
        ignored = len(mine) - len(trusted_items)
        block, caution = [], []
        for i in trusted_items:
            hay = "%s %s" % (i["title"], i.get("summary") or "")
            if RED_FLAGS.search(hay):
                block.append("%s: %s" % (i["source"], i["title"][:120]))
            elif i.get("important") or set(i.get("tags", [])) & {"earnings", "deal", "capital", "people"}:
                caution.append("%s: %s" % (i["source"], i["title"][:120]))
        for day, purpose in meetings.get(t, []):
            ahead = (day - today).days
            if 0 <= ahead <= 1 and re.search(r"result", purpose, re.I):
                block.append("board meeting on results %s: an intraday trade could meet the announcement"
                             % day.isoformat())
            elif 0 <= ahead <= 3:
                caution.append("board meeting %s: %s" % (day.isoformat(), purpose[:80]))
        seen = set()
        for dl in sorted(deals, key=lambda d: -d["value_cr"]):
            key = (dl["symbol"], dl["client"], dl["side"], dl["qty"])
            if dl["symbol"] == t and dl["value_cr"] >= DEAL_CR and key not in seen:
                seen.add(key)
                caution.append("NSE %s deal: %s %s %s shares at %.2f (Rs %.0f crore)"
                               % (dl["kind"], dl["client"][:40], dl["side"].lower(), "{:,}".format(dl["qty"]),
                                  dl["price"], dl["value_cr"]))
        mv = next((m for m in moves if m["ticker"] == t), None)
        if mv and abs(mv["pct"]) >= move_pct and not trusted_items:
            caution.append("moved %+.2f%% with no trusted story behind it" % mv["pct"])
        verdict = "BLOCK" if block else "CAUTION" if caution else "CLEAR"
        out[t] = {"verdict": verdict, "reasons": block or caution or ["no trusted source raised a flag"],
                  "trusted_items": len(trusted_items), "untrusted_ignored": ignored,
                  "sources": [{"source": i["source"], "title": i["title"], "link": i["link"],
                               "time": i["time"].isoformat() if i["time"] else None} for i in trusted_items[:10]]}
    return out


def collect(fetcher, watch, filings=True, errors=None, per_ticker=8):
    """watch = {ticker: company name}. A ticker without a name gets no headlines.
    Headlines: the newest `per_ticker` for each ticker. Filings: all of them."""
    errors = [] if errors is None else errors
    items = []
    for t in sorted(watch):
        if not watch[t]:
            errors.append("headlines for %s: no company name (run trader-scanner universe)" % t)
            continue
        try:
            got = parse_gnews(fetcher.get(gnews_url(watch[t]), "gnews-%s.xml" % t), t)
        except NewsError as exc:
            errors.append("headlines for %s: %s" % (t, exc))
            continue
        epoch = _dt.datetime(1970, 1, 1, tzinfo=_dt.timezone.utc)
        items += sorted(got, key=lambda i: i["time"] or epoch, reverse=True)[:per_ticker]
    if filings:
        try:
            items += parse_nse_announcements(fetcher.get(NSE_ANN, "nse-announcements.xml"), watch)
        except NewsError as exc:
            errors.append("NSE announcements: %s" % exc)
    return items


def select(items, state, now, hours=48, show_all=False):
    """Items within the window; only unseen ones unless show_all."""
    seen = state.setdefault("seen", {})
    cutoff = now - _dt.timedelta(hours=hours)
    ahead = now + _dt.timedelta(minutes=10)  # a pinned --now: nothing from after it
    out = []
    for it in items:
        if it["time"] is not None and (it["time"] < cutoff or it["time"] > ahead):
            continue
        fp = fingerprint(it)
        it["new"] = fp not in seen
        if it["new"] or show_all:
            out.append(it)
    out.sort(key=lambda i: (i["time"] or now), reverse=True)
    return out


def remember(items, state, now):
    seen = state.setdefault("seen", {})
    stamp = now.isoformat()
    for it in items:
        seen.setdefault(fingerprint(it), stamp)
    cutoff = (now - _dt.timedelta(days=KEEP_DAYS)).isoformat()
    state["seen"] = {k: v for k, v in seen.items() if v >= cutoff}
    state["last_check"] = stamp


def render_moves(moves, move_pct=MOVE_PCT):
    out = []
    for m in moves:
        flag = "MOVING" if abs(m["pct"]) >= move_pct else ""
        when = (" at %s IST" % to_ist(m["time"]).strftime("%H:%M")) if m.get("time") else ""
        out.append("%-10s ₹%s %+.2f%% vs yesterday's close ₹%s%s  %s" % (
            m["ticker"], "{:,.2f}".format(m["price"]), m["pct"], "{:,.2f}".format(m["prev_close"]),
            when, flag))
    return out


def render(items, errors, now, moves=None, move_pct=MOVE_PCT):
    out = render_moves(moves or [], move_pct)
    if out:
        out.append("")
    if not items:
        out.append("Nothing new.")
    for it in items:
        when = to_ist(it["time"]).strftime("%Y-%m-%d %H:%M IST") if it["time"] else "time unknown"
        mark = "!" if it.get("important") else " "
        who = ",".join(it["touches"]) or it["ticker"]
        out.append("%s %s  %-11s %-16s %s" % (mark, when, who, it["source"][:16], it["title"]))
        extra = []
        if it["tags"]:
            extra.append("tags: " + ", ".join(it["tags"]))
        extra.append(it["link"])
        out.append("      " + "  ".join(extra))
    for e in errors:
        out.append("note: %s" % e)
    out.append("Checked %s. Headlines are leads, not facts; open the story before acting. "
               "Not financial advice." % to_ist(now).strftime("%Y-%m-%d %H:%M IST"))
    return "\n".join(out) + "\n"


def _json_ready(items):
    out = []
    for it in items:
        d = dict(it)
        d["time"] = it["time"].isoformat() if it["time"] else None
        out.append(d)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tickers", nargs="*", help="NSE symbols; default: watchlist + plan + portfolio")
    ap.add_argument("--portfolio", default="trader/portfolio.json")
    ap.add_argument("--watchlist", default="trader/watchlist.json")
    ap.add_argument("--plan", default="trader/plan.json")
    ap.add_argument("--universe", default="trader/universe.txt", help="SYMBOL|Name file for company names")
    ap.add_argument("--state", default="trader/state/news.json")
    ap.add_argument("--hours", type=float, default=48, help="ignore items older than this")
    ap.add_argument("--all", action="store_true", help="show seen items too")
    ap.add_argument("--no-filings", action="store_true", help="headlines only, no NSE announcements")
    ap.add_argument("--per-ticker", type=int, default=8, help="newest headlines kept per ticker (8)")
    ap.add_argument("--gate", action="store_true",
                    help="trusted sources only: CLEAR / CAUTION / BLOCK per ticker -> trader/newsgate.json")
    ap.add_argument("--gate-out", default="trader/newsgate.json")
    ap.add_argument("--config", default="trader/config.json", help="trusted_sources, if you set your own")
    ap.add_argument("--no-moves", action="store_true", help="skip the price line per ticker")
    ap.add_argument("--move-pct", type=float, default=MOVE_PCT, help="flag a move this big (percent)")
    ap.add_argument("--offline", metavar="DIR")
    ap.add_argument("--now", help="ISO time, for reproducible runs")
    ap.add_argument("--dry-run", action="store_true", help="do not update the state file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    known = watch_from_files(args.portfolio, args.watchlist, args.plan)
    if args.tickers:
        watch = {t.upper(): known.get(t.upper()) for t in args.tickers}
    else:
        watch = known
    if not watch:
        print("news: no tickers. Pass --tickers, or run /trader-scanner first (it writes "
              "trader/watchlist.json).", file=sys.stderr)
        return 2
    universe = names_from_universe(args.universe)
    for t in watch:
        watch[t] = watch[t] or universe.get(t)
    now = parse_time(args.now) if args.now else _dt.datetime.now(_dt.timezone.utc)
    state = load_json(args.state) or {}
    errors = []
    fetcher = Fetcher(offline=args.offline)
    moves = [] if args.no_moves else collect_moves(fetcher, watch, errors)
    for m in moves:  # Yahoo's longName fills a name the universe file did not have
        if not watch.get(m["ticker"]) and m.get("name"):
            watch[m["ticker"]] = m["name"]
    items = collect(fetcher, watch, filings=not args.no_filings, errors=errors, per_ticker=args.per_ticker)
    items = dedupe(tag(items, watch))
    if args.gate:
        return run_gate(args, fetcher, watch, items, moves, now, errors)
    shown = select(items, state, now, hours=args.hours, show_all=args.all)
    if args.json:
        mv = [dict(m, time=m["time"].isoformat() if m.get("time") else None,
                   moving=abs(m["pct"]) >= args.move_pct) for m in moves]
        print(json.dumps({"checked": now.isoformat(), "moves": mv, "items": _json_ready(shown),
                          "notes": errors}, indent=2))
    else:
        sys.stdout.write(render(shown, errors, now, moves, args.move_pct))
    if not args.dry_run:
        remember(items, state, now)
        folder = os.path.dirname(args.state)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.state, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)
            fh.write("\n")
    return 0 if any(i["new"] for i in shown) else 1


def run_gate(args, fetcher, watch, items, moves, now, errors):
    cfg = load_json(args.config) or {}
    trusted = tuple(cfg.get("trusted_sources") or TRUSTED)
    meetings = {}
    try:
        meetings = parse_board_meetings(fetcher.get(NSE_BOARD, "nse-board-meetings.xml"), watch)
    except NewsError as exc:
        errors.append("NSE board meetings: %s" % exc)
    deals = []
    for kind in ("block", "bulk"):
        try:
            deals += parse_deals(fetcher.get(NSE_DEALS % kind, "%s.csv" % kind).decode("utf-8", "replace"), kind)
        except NewsError as exc:
            errors.append("NSE %s deals: %s" % (kind, exc))
    verdicts = gate(watch, items, moves, meetings, now, args.hours, args.move_pct, trusted, deals)
    doc = {"created_by": "trader-news --gate", "date": to_ist(now).date().isoformat(),
           "checked_at": now.isoformat(), "hours": args.hours, "trusted_sources": list(trusted),
           "notes": errors, "symbols": verdicts}
    if not args.dry_run:
        folder = os.path.dirname(args.gate_out)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(args.gate_out, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")
    if args.json:
        print(json.dumps(doc, indent=2))
        return 1 if any(v["verdict"] == "BLOCK" for v in verdicts.values()) else 0
    for t, v in verdicts.items():
        print("%-7s %-10s %s" % (v["verdict"], t, "; ".join(v["reasons"])[:220]))
        print("        %d trusted item(s); %d from other sources ignored" % (v["trusted_items"],
                                                                           v["untrusted_ignored"]))
    for e in errors:
        print("note: %s" % e)
    print("CLEAR means no trusted source raised a flag in the last %g hours, not that the trade is good."
          % args.hours)
    if not args.dry_run:
        print("Wrote %s (trader-risk reads it when \"require_news_gate\" is true)." % args.gate_out)
    return 1 if any(v["verdict"] == "BLOCK" for v in verdicts.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
