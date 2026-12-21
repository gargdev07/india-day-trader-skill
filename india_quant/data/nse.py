"""NSE end-of-day bhavcopies: download (into the raw store) and parse into one schema.

Formats (verified 2026-11-01 against nsearchives.nseindia.com):
  UDiFF (from 2024-07-08; also published for some earlier days):
    content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip
    content/fo/BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip
  Legacy (up to 2024-07-05):
    content/historical/EQUITIES/YYYY/MON/cmDDMONYYYYbhav.csv.zip
    content/historical/DERIVATIVES/YYYY/MON/foDDMONYYYYbhav.csv.zip
A weekday with no file (HTTP 404) is recorded as "not published": NSE publishes
nothing on trading holidays.

Normalised cash row: date, symbol, series, isin, open, high, low, close, last,
prev_close, volume (shares), turnover (INR), trades.
Normalised F&O row: date, instrument (FUTIDX, FUTSTK, OPTIDX, OPTSTK), symbol,
expiry, strike, option_type (CE / PE / None), open, high, low, close, settle,
contracts, value (INR notional), oi (shares), oi_change (shares), underlying
(UDiFF only), lot, lot_source ("exchange" from UDiFF; "unavailable" in legacy
files, which carry no lot size).

Lot sizes are NOT estimated for legacy files. Estimating them as value /
(contracts x price) was measured contract by contract on 2024-07-05, the one
day published in both formats: all 544 traded futures came within 2 % of the
exchange's lot, but only 163 exactly (e.g. LAURUSLABS 1,672 vs 1,700), and no
rounding rule recovers the round exchange numbers reliably. A lot that is off
by 1-2 % biases every rupee P&L, so legacy F&O rows carry lot=None, and rupee
results before 2024-07-08 are marked not computable until an authoritative lot
history is added. Per-unit (points) research is unaffected.
"""

import csv
import datetime as _dt
import functools
import io
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

from .store import STATUS_NOT_PUBLISHED, STATUS_OK

BASE = "https://nsearchives.nseindia.com/"
UA = "Mozilla/5.0 (compatible; india-quant/0.1; research use)"
UDIFF_FROM = _dt.date(2024, 7, 8)
PARSER_VERSION = "nse-bhav-1"
INSTRUMENTS = {"IDF": "FUTIDX", "STF": "FUTSTK", "IDO": "OPTIDX", "STO": "OPTSTK"}


class NSEDataError(RuntimeError):
    pass


class NSEHostUnavailable(NSEDataError):
    """DNS failed for this host during the current fetch run."""


def url_for(segment, d, fmt=None):
    """(format, url) for a segment ("cm" or "fo") and date."""
    fmt = fmt or ("udiff" if d >= UDIFF_FROM else "legacy")
    if segment not in ("cm", "fo"):
        raise NSEDataError("segment is cm or fo, not %r" % segment)
    if fmt == "udiff":
        return fmt, BASE + "content/%s/BhavCopy_NSE_%s_0_0_0_%s_F_0000.csv.zip" % (segment, segment.upper(),
                                                                                   d.strftime("%Y%m%d"))
    mon = d.strftime("%b").upper()
    folder, pre = ("EQUITIES", "cm") if segment == "cm" else ("DERIVATIVES", "fo")
    return fmt, BASE + "content/historical/%s/%d/%s/%s%s%s%dbhav.csv.zip" % (folder, d.year, mon, pre,
                                                                              d.strftime("%d"), mon, d.year)


class Fetcher:
    """Polite HTTP: a pause between requests, bounded retries with back-off on 429 / 5xx / network errors.

    A 429 waits what its Retry-After header asks (seconds or an HTTP date), never more than max_wait, else the usual
    back-off. Any other 4xx (403 included) is not retried. The error raised after the retries carries http_status."""

    def __init__(self, pause=0.6, retries=3, backoff=5.0, opener=None, sleep=time.sleep, max_wait=120.0):
        self.pause, self.retries, self.backoff, self.max_wait = pause, retries, backoff, max_wait
        self.opener = opener or (lambda req: urllib.request.urlopen(req, timeout=60))
        self.sleep = sleep
        self._last = 0.0
        self._dns_failures = {}

    @staticmethod
    def retry_after(e):
        """Seconds a 429's Retry-After header asks for, or None."""
        v = (getattr(e, "headers", None) or {}).get("Retry-After")
        if not v:
            return None
        try:
            return max(0.0, float(v))
        except ValueError:
            pass
        try:
            from email.utils import parsedate_to_datetime
            when = parsedate_to_datetime(v)
            return max(0.0, (when - _dt.datetime.now(when.tzinfo or _dt.timezone.utc)).total_seconds())
        except (TypeError, ValueError, IndexError):
            return None

    def get(self, url):
        """-> (status, bytes): (200, data) or (404, b""). Raises NSEDataError after the retries."""
        host = urllib.parse.urlsplit(url).hostname
        if host in self._dns_failures:
            raise NSEHostUnavailable("%s for %s; retry in a new run" % (self._dns_failures[host], url))
        last, code, body = None, None, b""
        for attempt in range(self.retries + 1):
            gap = time.time() - self._last
            if gap < self.pause:
                self.sleep(self.pause - gap)
            self._last = time.time()
            wait = self.backoff * (attempt + 1)
            try:
                with self.opener(urllib.request.Request(url, headers={"User-Agent": UA})) as r:
                    return 200, r.read()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return 404, b""
                last, code = "HTTP %d" % e.code, e.code
                if e.code != 429 and e.code < 500:
                    try:                                  # kept for diagnostics, never interpreted here
                        body = e.read(2000) if e.fp is not None else b""
                    except Exception:
                        body = b""
                    break
                if e.code == 429 and self.retry_after(e) is not None:
                    wait = self.retry_after(e)
            except (urllib.error.URLError, OSError) as e:
                reason = getattr(e, "reason", e)
                if isinstance(reason, socket.gaierror):
                    self._dns_failures[host] = str(reason)
                    raise NSEHostUnavailable("DNS lookup failed: %s for %s" % (reason, url)) from e
                last, code = str(getattr(e, "reason", e)), None
            if attempt < self.retries:
                self.sleep(min(wait, self.max_wait))
        err = NSEDataError("%s for %s" % (last, url))
        err.http_status, err.body = code, body
        raise err


def fetch(store, fetcher, segment, d, refetch=False):
    """Download one bhavcopy into the raw store (once, unless refetch). -> the meta record."""
    key = "%s.csv.zip" % d.isoformat()
    m = store.meta("nse", segment, key)
    if m is not None and not refetch:
        return m
    fmt, url = url_for(segment, d)
    status, data = fetcher.get(url)
    if status == 404 and fmt == "legacy":
        # a few days around the switch exist only in one format: try the other before calling it absent
        fmt2, url2 = url_for(segment, d, "udiff")
        status, data = fetcher.get(url2)
        url = url2 if status == 200 else url
    if status == 200:
        validate(segment, data, expected_date=d)
    return store.put("nse", segment, key, data, url, STATUS_OK if status == 200 else STATUS_NOT_PUBLISHED)


def import_udiff(store, path):
    """Import an official UDiFF ZIP using its NSE filename and the dates in its rows."""
    match = re.fullmatch(r"BhavCopy_NSE_(CM|FO)_0_0_0_(\d{8})_F_0000\.csv(?: \(\d+\))?\.zip", path.name)
    if not match:
        raise NSEDataError("unrecognised NSE UDiFF filename: %s" % path.name)
    segment, date_text = match.groups()
    segment = segment.lower()
    try:
        d = _dt.datetime.strptime(date_text, "%Y%m%d").date()
    except ValueError as exc:
        raise NSEDataError("invalid session in NSE filename: %s" % path.name) from exc
    payload = path.read_bytes()
    fmt, rows = validate(segment, payload, expected_date=d)
    if fmt != "udiff":
        raise NSEDataError("expected UDiFF in %s, got %s" % (path.name, fmt))
    archive = "all-reports" if segment == "cm" else "all-reports-derivatives"
    key = "%s.csv.zip" % d.isoformat()
    _, url = url_for(segment, d, fmt)
    meta = store.put("nse", segment, key, payload, url,
                     extra={"retrieved_via": "https://www.nseindia.in/" + archive})
    return segment, d, len(rows), meta


def validate(segment, data, expected_date=None):
    """A downloaded bhavcopy must open, hold one CSV and parse into at least one row. -> (format, rows)."""
    try:
        fmt, rows = (parse_cm if segment == "cm" else parse_fo)(data)
    except NSEDataError:
        raise
    except Exception as e:                   # zipfile.BadZipFile, a truncated stream, an unexpected layout
        raise NSEDataError("invalid %s file: %s" % (segment, e)) from e
    if not rows:
        raise NSEDataError("invalid %s file: no rows" % segment)
    if expected_date is not None:
        dates = {row["date"] for row in rows}
        if dates != {expected_date}:
            raise NSEDataError("expected %s %s, file contains sessions %s" %
                               (segment, expected_date, ", ".join(sorted(map(str, dates)))))
    return fmt, rows


# ---------------------------------------------------------------- parsing

def _csv_from_zip(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    names = [n for n in z.namelist() if n.lower().endswith(".csv")]
    if len(names) != 1:
        raise NSEDataError("expected one CSV in the zip, found %s" % z.namelist())
    text = z.read(names[0]).decode("utf-8-sig", "replace")
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise NSEDataError("empty bhavcopy")
    hdr = [h.strip() for h in rows[0]]
    return [dict(zip(hdr, [c.strip() for c in r])) for r in rows[1:] if any(c.strip() for c in r)]


def _f(x):
    x = (x or "").replace(",", "").strip()
    if x in ("", "-"):
        return None
    return float(x)


def _i(x):
    v = _f(x)
    return None if v is None else int(round(v))


@functools.lru_cache(maxsize=4096)   # a day's file repeats the same few dates tens of thousands of times
def _date(x):
    x = (x or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d-%B-%Y", "%d-%b-%y"):   # some 2020 legacy files: 13-Jul-20
        try:
            return _dt.datetime.strptime(x, fmt).date()
        except ValueError:
            pass
    raise NSEDataError("unreadable date %r" % x)


def detect_format(rows):
    if not rows:
        raise NSEDataError("no rows")
    return "udiff" if "TradDt" in rows[0] else "legacy"


def parse_cm(data):
    rows = _csv_from_zip(data)
    fmt = detect_format(rows)
    out = []
    for r in rows:
        if fmt == "udiff":
            out.append({"date": _date(r["TradDt"]), "symbol": r["TckrSymb"], "series": r["SctySrs"], "isin": r["ISIN"],
                        "open": _f(r["OpnPric"]), "high": _f(r["HghPric"]), "low": _f(r["LwPric"]),
                        "close": _f(r["ClsPric"]), "last": _f(r["LastPric"]), "prev_close": _f(r["PrvsClsgPric"]),
                        "volume": _i(r["TtlTradgVol"]), "turnover": _f(r["TtlTrfVal"]),
                        "trades": _i(r.get("TtlNbOfTxsExctd"))})
        else:
            out.append({"date": _date(r["TIMESTAMP"]), "symbol": r["SYMBOL"], "series": r["SERIES"], "isin": r["ISIN"],
                        "open": _f(r["OPEN"]), "high": _f(r["HIGH"]), "low": _f(r["LOW"]), "close": _f(r["CLOSE"]),
                        "last": _f(r["LAST"]) or None,  # legacy writes 0 where UDiFF leaves it blank
                        "prev_close": _f(r["PREVCLOSE"]), "volume": _i(r["TOTTRDQTY"]),
                        "turnover": _f(r["TOTTRDVAL"]), "trades": _i(r.get("TOTALTRADES"))})
    return fmt, out


def parse_fo(data):
    rows = _csv_from_zip(data)
    fmt = detect_format(rows)
    out = []
    for r in rows:
        if fmt == "udiff":
            inst = INSTRUMENTS.get(r["FinInstrmTp"])
            if inst is None:
                continue
            opt = r["OptnTp"] or None
            out.append({"date": _date(r["TradDt"]), "instrument": inst, "symbol": r["TckrSymb"],
                        "expiry": _date(r["XpryDt"]), "strike": _f(r["StrkPric"]) if opt else None,
                        "option_type": opt, "open": _f(r["OpnPric"]), "high": _f(r["HghPric"]),
                        "low": _f(r["LwPric"]), "close": _f(r["ClsPric"]), "settle": _f(r["SttlmPric"]),
                        "contracts": _i(r["TtlTradgVol"]), "value": _f(r["TtlTrfVal"]),
                        "oi": _i(r["OpnIntrst"]), "oi_change": _i(r["ChngInOpnIntrst"]),
                        "underlying": _f(r["UndrlygPric"]), "lot": _i(r["NewBrdLotQty"]), "lot_source": "exchange"})
        else:
            opt = r["OPTION_TYP"] if r["OPTION_TYP"] in ("CE", "PE") else None
            val = _f(r["VAL_INLAKH"])
            out.append({"date": _date(r["TIMESTAMP"]), "instrument": r["INSTRUMENT"], "symbol": r["SYMBOL"],
                        "expiry": _date(r["EXPIRY_DT"]), "strike": _f(r["STRIKE_PR"]) if opt else None,
                        "option_type": opt, "open": _f(r["OPEN"]), "high": _f(r["HIGH"]), "low": _f(r["LOW"]),
                        "close": _f(r["CLOSE"]), "settle": _f(r["SETTLE_PR"]), "contracts": _i(r["CONTRACTS"]),
                        "value": None if val is None else val * 1e5, "oi": _i(r["OPEN_INT"]),
                        "oi_change": _i(r["CHG_IN_OI"]), "underlying": None, "lot": None,
                        "lot_source": "unavailable"})
    return fmt, out
