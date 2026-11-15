"""Kotak's scrip master: NSE symbol -> the token the feed subscribes to.

GET <baseUrl>/script-details/1.0/masterscrip/file-paths (Authorization: the access token only) lists the day's CSV files
(date-stamped, "changes daily"); the CSV itself is downloaded without auth headers, as the official SDK does. The file
is saved beside that day's journal, so a recorded session always says which master resolved its tokens.

The CSV's columns are not documented. The SDK reads pSymbolName and strips whitespace from header names (one header,
"dStrikePrice;", keeps a trailing semicolon). This module needs pSymbol (the token) and pTrdSymbol, uses pSymbolName,
pGroup and pExchSeg when present, and refuses to guess: a symbol with no match, or more than one, is reported.
"""

import csv
import io
import json
import urllib.request
from pathlib import Path

from ..feed import InstrumentRef

FILE_PATHS = "/script-details/1.0/masterscrip/file-paths"


class ScripMasterError(RuntimeError):
    pass


def _get(url, headers, opener, timeout=60):
    req = urllib.request.Request(url, headers=headers)
    with (opener or (lambda r: urllib.request.urlopen(r, timeout=timeout)))(req) as resp:
        return resp.read()


def file_paths(base_url, access_token, opener=None):
    """-> [csv urls]."""
    if not base_url:
        raise ScripMasterError("no base URL: log in first")
    raw = _get(base_url.rstrip("/") + FILE_PATHS, {"Authorization": access_token, "Accept": "application/json"}, opener)
    doc = json.loads(raw.decode("utf-8"))
    data = doc.get("data") or {}
    paths = data.get("filesPaths") or []
    base = (data.get("baseFolder") or "").rstrip("/")
    out = [p if p.startswith("http") else "%s/%s" % (base, p.lstrip("/")) for p in paths if isinstance(p, str)]
    if not out:
        raise ScripMasterError("the file-paths response lists no files")
    return out


def download(base_url, access_token, segment, out_dir, opener=None):
    """The segment's CSV (for nse_cm the -v1 file when listed), saved in out_dir. -> its path."""
    urls = [u for u in file_paths(base_url, access_token, opener) if segment in u.rsplit("/", 1)[-1]]
    if not urls:
        raise ScripMasterError("no scrip master file for %s" % segment)
    urls.sort(key=lambda u: ("-v1" not in u, u))
    data = _get(urls[0], {}, opener)
    path = Path(out_dir) / urls[0].rsplit("/", 1)[-1]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _norm(h):
    return h.strip().rstrip(";").strip()


def rows(path):
    text = Path(path).read_bytes().decode("utf-8-sig", "replace")
    rd = csv.reader(io.StringIO(text))
    try:
        head = [_norm(h) for h in next(rd)]
    except StopIteration:
        raise ScripMasterError("%s is empty" % path)
    for need in ("pSymbol", "pTrdSymbol"):
        if need not in head:
            raise ScripMasterError("%s has no %s column (columns: %s)" % (Path(path).name, need, ", ".join(head[:25])))
    for r in rd:
        if r:
            yield {head[i]: (r[i].strip() if i < len(r) else "") for i in range(len(head))}


def resolve(path, symbols, segment="nse_cm", series="EQ", details=None):
    """NSE symbols -> ([InstrumentRef], {symbol: problem}). A cash symbol matches pTrdSymbol "<SYMBOL>-<series>", else
    pSymbolName with pGroup == series. Exactly one match, or a problem. A token that is not a positive integer is a
    malformed row, never a match. `details`, when given, receives {symbol: the matched row} (its pISIN, when the file
    has one, is checked against NSE's by broker.universe)."""
    want = {s.strip().upper() for s in symbols if s.strip()}
    found = {s: [] for s in want}
    for r in rows(path):
        if r.get("pExchSeg") and r["pExchSeg"].lower() != segment:
            continue
        trd = r["pTrdSymbol"].upper()
        name = (r.get("pSymbolName") or "").upper()
        grp = (r.get("pGroup") or "").upper()
        for s in want:
            if trd == "%s-%s" % (s, series) or (name == s and grp == series and trd in (s, "%s-%s" % (s, series))):
                found[s].append(r)
    out, problems = [], {}
    for s in sorted(want):
        toks = {r["pSymbol"] for r in found[s]}
        bad = sorted(t for t in toks if not (t.isdigit() and int(t) > 0))
        if not toks:
            problems[s] = "not in the scrip master as %s series %s" % (segment, series)
        elif bad:
            problems[s] = "malformed token %s in the scrip master" % ", ".join(repr(t) for t in bad)
        elif len(toks) > 1:
            problems[s] = "ambiguous: tokens %s" % ", ".join(sorted(toks))
        else:
            out.append(InstrumentRef(segment, toks.pop(), s))
            if details is not None:
                details[s] = found[s][0]
    return out, problems


def parse_tokens(text):
    """"nse_cm|2885,nse_cm|11536" -> [InstrumentRef] (no symbol: the ack's trading symbol names them)."""
    out = []
    for part in (text or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "|" not in part:
            raise ValueError("token %r is not <segment>|<token>" % part)
        seg, tok = part.split("|", 1)
        out.append(InstrumentRef(seg.strip(), tok.strip()))
    return out
