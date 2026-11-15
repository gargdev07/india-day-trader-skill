"""Source adapters. Each source is one class with fetch() (network, rate-limited) and parse(bytes, received_at)
(pure, tested on fixtures). A provider can be replaced without touching anything downstream.

Only openly published feeds are used (docs/NEWS_SOURCE_AUDIT.md): exchange and regulator RSS. Nothing here logs in,
sends cookies, or calls an exchange website's internal API; those are not public feeds, and their terms do not cover
automated use. A publisher feed is used for headlines only (no article text is stored or redistributed).
"""

import datetime as _dt
import email.utils
import html
import re
import time
import urllib.request
import xml.etree.ElementTree as ET

from .schema import RawItem

IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
UA = "india-quant-news/1.0 (personal research; low rate)"


class SourceError(RuntimeError):
    pass


def _clean(s):
    # RBI's feed carries U+FFFD where its pages have curly quotes: shown as an apostrophe, never as a broken character
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).replace("�", "'").strip()


def parse_rfc822(s):
    """RFC 822 date (RSS) -> IST ISO, or None."""
    try:
        t = email.utils.parsedate_to_datetime(s.strip())
    except (TypeError, ValueError, IndexError):
        return None
    if t is None:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=IST)                 # a feed without a zone (seen on Indian regulator feeds): IST
    return t.astimezone(IST).isoformat()


def parse_nse_time(s):
    """NSE's RSS time "16-Nov-2026 00:38:35" (IST, no zone) -> IST ISO, or None."""
    for fmt in ("%d-%b-%Y %H:%M:%S", "%d-%b-%Y %H:%M"):
        try:
            return _dt.datetime.strptime(s.strip(), fmt).replace(tzinfo=IST).isoformat()
        except (ValueError, AttributeError):
            pass
    return None


def parse_sebi_time(s):
    """SEBI's "15 Nov 2026 22:00:06" or "15 Nov, 2026 +0530" style -> IST ISO, or None."""
    t = parse_rfc822(s or "")
    if t:
        return t
    for fmt in ("%d %b %Y %H:%M:%S", "%d %b, %Y", "%d %b %Y"):
        try:
            return _dt.datetime.strptime((s or "").strip(), fmt).replace(tzinfo=IST).isoformat()
        except ValueError:
            pass
    return None


def decode(data):
    """Feed bytes -> text: UTF-8 when it is valid UTF-8, else Windows-1252 (RBI's feed sends cp1252 quotes)."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def _items(data, what):
    text = re.sub(r"<\?xml[^>]*\?>", "", decode(data), count=1).strip()
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as e:
        raise SourceError("%s: not valid XML (%s)" % (what, e))
    return root.iter("item")


def _t(el, name):
    x = el.find(name)
    return (x.text or "").strip() if x is not None and x.text else ""


class Source:
    name = "source"
    url = None
    kind = "rss"
    credibility = 0.5
    scope = "company"
    min_interval = 60.0                 # seconds between polls (rate limit kept on our side)
    stale_after = 3600.0                # seconds without a successful poll before the source is STALE
    mandatory = False                   # when True, a stale or failing source blocks new entries (news gate)
    licence = ""

    def __init__(self, opener=None, clock=time.time):
        self._open = opener or (lambda req: urllib.request.urlopen(req, timeout=20))
        self.clock = clock
        self.last_attempt = None
        self.last_success = None
        self.errors = 0
        self.last_error = None

    def due(self):
        return self.last_attempt is None or self.clock() - self.last_attempt >= self.min_interval

    def fetch(self):
        """-> raw bytes. Raises SourceError on any failure (the caller records it; nothing else is affected)."""
        self.last_attempt = self.clock()
        req = urllib.request.Request(self.url, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with self._open(req) as resp:
                status = getattr(resp, "status", 200)
                if status == 429:
                    raise SourceError("rate limited (HTTP 429)")
                data = resp.read()
        except SourceError:
            self.errors += 1
            raise
        except Exception as e:
            self.errors += 1
            self.last_error = "%s: %s" % (type(e).__name__, e)
            raise SourceError(self.last_error) from None
        return data

    def ok(self):
        self.last_success = self.clock()
        self.last_error = None

    def health(self, now=None):
        now = now if now is not None else self.clock()
        if self.last_success is None:
            state = "never polled" if self.last_attempt is None else "failing"
        elif now - self.last_success > self.stale_after:
            state = "stale"
        else:
            state = "ok"
        return {"source": self.name, "state": state, "mandatory": self.mandatory, "errors": self.errors,
                "last_error": self.last_error,
                "last_success_age_s": round(now - self.last_success, 1) if self.last_success else None}

    def parse(self, data, received_at):
        raise NotImplementedError


class NSEAnnouncements(Source):
    """NSE's published corporate-filings RSS: every listed company's announcements as disseminated. The title is the
    company NAME (resolved to a symbol later); the description carries the subject after "|SUBJECT:"."""
    name = "nse_announcements"
    url = "https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml"
    credibility = 1.0
    min_interval = 60.0
    stale_after = 1800.0
    licence = "NSE public RSS (nsearchives). Exchange data: personal use; redistribution needs NSE's licence"

    def parse(self, data, received_at):
        out = []
        for it in _items(data, self.name):
            company, desc = _clean(_t(it, "title")), _clean(_t(it, "description"))
            subject = desc.split("|SUBJECT:", 1)[1].strip() if "|SUBJECT:" in desc else None
            out.append(RawItem(self.name, "%s: %s" % (company, subject or desc[:160]), parse_nse_time(_t(it, "pubDate")),
                               received_at, ref=_t(it, "link") or None, body=desc[:1000], company=company,
                               subject=subject, raw={"pubDate": _t(it, "pubDate")}))
        return out


class NSEBoardMeetings(Source):
    """NSE's published board-meetings RSS: SCHEDULED meetings (results, fund raising, dividends) with their dates."""
    name = "nse_board_meetings"
    url = "https://nsearchives.nseindia.com/content/RSS/Board_Meetings.xml"
    credibility = 1.0
    min_interval = 900.0
    stale_after = 86400.0
    licence = NSEAnnouncements.licence

    def parse(self, data, received_at):
        out = []
        for it in _items(data, self.name):
            company, desc = _clean(_t(it, "title")), _clean(_t(it, "description"))
            m = re.search(r"(\d{1,2}-[A-Za-z]{3}-\d{4})", desc)
            when = None
            if m:
                try:
                    when = _dt.datetime.strptime(m.group(1), "%d-%b-%Y").replace(tzinfo=IST).isoformat()
                except ValueError:
                    when = None
            out.append(RawItem(self.name, "%s: board meeting %s" % (company, desc[:160]), parse_nse_time(_t(it, "pubDate")),
                               received_at, ref=_t(it, "link") or None, body=desc[:1000], company=company,
                               subject="Board Meeting", raw={"pubDate": _t(it, "pubDate"), "meeting_date": when}))
        return out


class RegulatorRSS(Source):
    scope = "market"
    credibility = 1.0
    min_interval = 600.0
    stale_after = 6 * 3600.0
    time_parser = staticmethod(parse_rfc822)

    def parse(self, data, received_at):
        out = []
        for it in _items(data, self.name):
            title = _clean(_t(it, "title"))
            out.append(RawItem(self.name, title, self.time_parser(_t(it, "pubDate")), received_at,
                               ref=_t(it, "link") or None, body=_clean(_t(it, "description"))[:1000],
                               raw={"pubDate": _t(it, "pubDate")}))
        return out


class RBIPress(RegulatorRSS):
    name = "rbi_press"
    url = "https://www.rbi.org.in/pressreleases_rss.xml"
    licence = "RBI public RSS. Government content; attribute RBI"


class SEBIUpdates(RegulatorRSS):
    name = "sebi"
    url = "https://www.sebi.gov.in/sebirss.xml"
    time_parser = staticmethod(parse_sebi_time)
    licence = "SEBI public RSS. Government content; attribute SEBI"


class PublisherRSS(RegulatorRSS):
    """A financial publisher's public headline feed: headlines and links only (no article text kept)."""
    credibility = 0.6
    min_interval = 300.0
    stale_after = 3600.0

    def __init__(self, name, url, licence="publisher RSS: personal, non-commercial use of headlines and links", **kw):
        super().__init__(**kw)
        self.name, self.url, self.licence = name, url, licence

    def parse(self, data, received_at):
        items = super().parse(data, received_at)
        for i in items:
            i.body = ""                                   # headlines only
        return items


REGISTRY = {"nse_announcements": NSEAnnouncements, "nse_board_meetings": NSEBoardMeetings, "rbi_press": RBIPress,
            "sebi": SEBIUpdates}


def build(cfg, opener=None, clock=time.time):
    """Sources from config/news/news.json's "sources" list."""
    out = []
    for s in cfg.get("sources", []):
        if not s.get("enabled", True):
            continue
        if s["type"] == "publisher_rss":
            src = PublisherRSS(s["name"], s["url"], opener=opener, clock=clock)
        else:
            src = REGISTRY[s["type"]](opener=opener, clock=clock)
        for k in ("min_interval", "stale_after", "mandatory", "credibility"):
            if k in s:
                setattr(src, k, s[k])
        out.append(src)
    return out
