"""The explicitly classified instrument universe. No instrument trades until it is classified here.

What decides the class (NSE's own data, not a guess and not the broker's undocumented columns):
  * the ISIN, issued by NSDL. Its issuer-type character (the third) distinguishes:
        INE...  a security issued by a company (shares, and also its debentures, REIT / InvIT units)
        INF...  a mutual fund unit: on NSE's cash market that is an ETF (LIQUIDBEES, NIFTYBEES, GOLDBEES, ...)
        IN9...  a partly paid share
        IN0... IN1... IN2... IN3...  government securities, state development loans, T-bills
  * the NSE series: EQ is normal rolling settlement (intraday MIS allowed); BE / BZ are trade-for-trade (delivery only,
    no intraday); SM / ST / SZ are the SME platform; RR is a REIT, IV an InvIT; GB / GS / TB / SG government securities;
    anything else (N*, Y*, Z*, D*, ... debt and others) is not an equity.
  * the segment: nse_cm is the cash market; nse_fo rows are futures (option type XX) or options (CE / PE); an index is
    subscribed by name and is never orderable.

The reference is NSE's bhavcopy-derived instrument table that the EOD pipeline already validates
(qdata/processed/instruments_cash.parquet: symbol, series, ISINs, first and last trading day), read only. The broker's
scrip master gives the token; when it also carries an ISIN (pISIN) the two must agree.

Only class EQUITY (series EQ, an INE ISIN, traded recently) is eligible for an equity-stock strategy. Every other
instrument is excluded with its reason, and so is every instrument whose classification is missing, ambiguous or
contradicted: an unknown instrument is never treated as an ordinary stock.
"""

import datetime as _dt
from collections import defaultdict

EQUITY, ETF, INDEX, FUTURE, OPTION = "EQUITY", "ETF", "INDEX", "FUTURE", "OPTION"
TRADE_FOR_TRADE, SME, REIT, INVIT = "EQUITY_TRADE_FOR_TRADE", "SME_EQUITY", "REIT", "INVIT"
PARTLY_PAID, GOVT, DEBT, OTHER, UNKNOWN = "PARTLY_PAID", "GOVERNMENT_SECURITY", "DEBT", "OTHER", "UNKNOWN"
# the classes an order could ever be placed in (paper or otherwise); an index never is
ORDERABLE = {EQUITY, ETF, FUTURE, OPTION, TRADE_FOR_TRADE, SME, REIT, INVIT, PARTLY_PAID, GOVT, DEBT, OTHER}
# the classes an equity-stock intraday strategy may trade unless it says otherwise (intraday: rolling settlement only)
EQUITY_STRATEGY_CLASSES = (EQUITY,)

T2T_SERIES = {"BE", "BZ"}
SME_SERIES = {"SM", "ST", "SZ"}
GOVT_SERIES = {"GB", "GS", "TB", "SG"}
MAX_STALE_DAYS = 10                    # a symbol NSE has not traded for longer than this is not current


def valid_isin(isin):
    """12 characters, 'IN', alphanumeric, and the ISO 6166 check digit (Luhn over the letters-as-numbers expansion)."""
    if not isin or len(isin) != 12 or not isin.isalnum() or not isin.isupper() or not isin.startswith("IN"):
        return False
    digits = "".join(str(int(ch, 36)) for ch in isin[:11])
    total, double = 0, True
    for d in reversed(digits):
        n = int(d) * 2 if double else int(d)
        total += n // 10 + n % 10
        double = not double
    return (10 - total % 10) % 10 == int(isin[11]) if isin[11].isdigit() else False


def classify_cash(series, isin):
    """An NSE cash-market listing -> (class, reason). Never EQUITY without both an EQ series and a valid INE ISIN."""
    series = (series or "").strip().upper()
    isin = (isin or "").strip().upper()
    if not series:
        return UNKNOWN, "no series"
    if not valid_isin(isin):
        return UNKNOWN, "no valid ISIN (%r)" % isin if isin else "no ISIN"
    issuer = isin[2]
    if issuer == "F":
        return ETF, "ISIN %s is a mutual fund unit (INF): an ETF" % isin
    if issuer == "9":
        return PARTLY_PAID, "ISIN %s is a partly paid share (IN9)" % isin
    if issuer in "0123" or series in GOVT_SERIES:
        return GOVT, "government security (ISIN %s, series %s)" % (isin, series)
    if issuer != "E":
        return UNKNOWN, "ISIN issuer type %r is not one this classifier knows" % issuer
    if series == "EQ":
        return EQUITY, "series EQ, company ISIN %s" % isin
    if series in T2T_SERIES:
        return TRADE_FOR_TRADE, "series %s is trade-for-trade: delivery only, no intraday" % series
    if series in SME_SERIES:
        return SME, "series %s is the SME platform" % series
    if series == "RR":
        return REIT, "series RR: REIT units"
    if series == "IV":
        return INVIT, "series IV: InvIT units"
    return DEBT if series[:1] in "NYZD" else OTHER, "series %s is not an equity series" % series


def classify_fo(row):
    """A scrip master derivatives row (nse_fo) -> (class, reason). Option type XX is a future (the official SDK maps
    "fut" to XX); CE / PE are options; anything else is unknown."""
    ot = (row.get("pOptionType") or "").strip().upper()
    if ot == "XX":
        return FUTURE, "nse_fo, option type XX: a future"
    if ot in ("CE", "PE"):
        return OPTION, "nse_fo, option type %s: an option" % ot
    return UNKNOWN, "nse_fo row with option type %r" % ot


class Reference:
    """NSE's cash-market listings: symbol -> series -> {isins, first, last}. Read only, from the EOD pipeline's table."""

    def __init__(self, rows, as_of=None, source="instruments_cash"):
        self.by_symbol = defaultdict(dict)
        self.source = source
        last_seen = None
        for r in rows:
            sym = (r.get("symbol") or "").strip().upper()
            ser = (r.get("series") or "").strip().upper()
            if not sym or not ser:
                continue
            isins = [i.strip().upper() for i in (r.get("isins") or "").split("|") if i.strip()]
            last = r.get("last")
            self.by_symbol[sym][ser] = {"isins": isins, "first": r.get("first"), "last": last}
            if last is not None and (last_seen is None or last > last_seen):
                last_seen = last
        self.as_of = as_of or last_seen

    @classmethod
    def from_qdata(cls, data_root):
        import pyarrow.parquet as pq
        from pathlib import Path
        p = Path(data_root) / "processed" / "instruments_cash.parquet"
        t = pq.read_table(p, columns=["symbol", "series", "isins", "first", "last"])
        return cls(t.to_pylist(), source=str(p.name))

    def listing(self, symbol, series="EQ"):
        return self.by_symbol.get(symbol.upper(), {}).get(series)


def classify_symbol(symbol, ref, series="EQ", broker_isin=None):
    """One NSE cash symbol -> {class, reason, isin, series, last_traded}. The ISINs NSE listed it under must all give
    the same class (a symbol that changed ISIN, as GOLDBEES did, is fine; one whose ISINs disagree is not)."""
    out = {"symbol": symbol, "series": series, "isin": None, "last_traded": None}
    if ref is None:
        return dict(out, **{"class": UNKNOWN, "reason": "no NSE reference table: cannot classify"})
    lst = ref.listing(symbol, series)
    if lst is None:
        other = sorted(ref.by_symbol.get(symbol.upper(), {}))
        why = "not listed by NSE in series %s" % series + (" (series %s only)" % ", ".join(other) if other else "")
        return dict(out, **{"class": UNKNOWN, "reason": why})
    out["last_traded"] = str(lst["last"]) if lst["last"] is not None else None
    if not lst["isins"]:
        return dict(out, **{"class": UNKNOWN, "reason": "NSE lists no ISIN for %s %s" % (symbol, series)})
    results = {classify_cash(series, i) for i in lst["isins"]}
    classes = {c for c, _ in results}
    out["isin"] = lst["isins"][-1]
    if len(classes) > 1:
        return dict(out, **{"class": UNKNOWN, "reason": "ISINs %s disagree on the class (%s)" % (
            ", ".join(lst["isins"]), ", ".join(sorted(classes)))})
    cls, why = sorted(results)[0]
    if broker_isin and broker_isin.strip().upper() not in lst["isins"]:
        return dict(out, **{"class": UNKNOWN, "reason": "the broker's ISIN %s is not NSE's (%s)" % (
            broker_isin, ", ".join(lst["isins"]))})
    if ref.as_of is not None and lst["last"] is not None and (ref.as_of - lst["last"]).days > MAX_STALE_DAYS:
        return dict(out, **{"class": UNKNOWN, "reason": "%s; but NSE last traded it on %s (reference to %s)" % (
            why, lst["last"], ref.as_of)})
    return dict(out, **{"class": cls, "reason": why})


def build(requested, resolved, problems, ref, indices=(), broker_isins=None, strategy_classes=EQUITY_STRATEGY_CLASSES):
    """The day's universe.

    requested      NSE symbols asked for
    resolved       [InstrumentRef] the scrip master gave them (token per symbol)
    problems       {symbol: why it did not resolve}
    ref            Reference (None: everything is UNKNOWN, so nothing is eligible)
    indices        [InstrumentRef] subscribed by name: INDEX, never orderable
    broker_isins   {symbol: pISIN} when the scrip master carries it

    -> {"instruments": {key: entry}, "excluded": {symbol: reason}, "eligible": [symbols], "summary": {...}}.
    Each entry: symbol, key, token, class, reason, isin, orderable, eligible (for an equity-stock strategy)."""
    broker_isins = broker_isins or {}
    out, excluded = {}, {}
    by_token = defaultdict(list)
    for r in resolved:
        by_token[r.key].append(r.symbol)
    sym_count = defaultdict(int)
    for r in resolved:
        sym_count[r.symbol] += 1
    for sym in sorted({s.strip().upper() for s in requested if s and s.strip()}):
        if sym in problems:
            excluded[sym] = "not resolved: %s" % problems[sym]
    for r in resolved:
        e = classify_symbol(r.symbol, ref, broker_isin=broker_isins.get(r.symbol))
        e.update(key=r.key, token=r.token, segment=r.segment)
        if len(by_token[r.key]) > 1:
            e["class"], e["reason"] = UNKNOWN, "token %s is shared by %s" % (r.key, ", ".join(sorted(by_token[r.key])))
        elif sym_count[r.symbol] > 1:
            e["class"], e["reason"] = UNKNOWN, "symbol %s resolved to more than one token" % r.symbol
        elif r.segment != "nse_cm":
            e["class"], e["reason"] = UNKNOWN, "segment %s is not the NSE cash market" % r.segment
        e["orderable"] = e["class"] in ORDERABLE
        e["eligible"] = e["class"] in strategy_classes
        if not e["eligible"]:
            excluded[r.symbol] = "%s: %s" % (e["class"], e["reason"])
        out[r.key] = e
    for i in indices:
        out[i.key] = {"symbol": i.symbol, "key": i.key, "token": i.token, "segment": i.segment, "class": INDEX,
                      "reason": "an index: market context only, never orderable", "isin": None, "series": None,
                      "last_traded": None, "orderable": False, "eligible": False}
    counts = defaultdict(int)
    for e in out.values():
        counts[e["class"]] += 1
    return {"reference": getattr(ref, "source", None), "reference_as_of": str(ref.as_of) if ref and ref.as_of else None,
            "strategy_classes": list(strategy_classes), "instruments": out, "excluded": excluded,
            "eligible": sorted(e["symbol"] for e in out.values() if e["eligible"]),
            "summary": {"requested": len({s.strip().upper() for s in requested if s and s.strip()}),
                        "resolved": len(resolved), "eligible": sum(1 for e in out.values() if e["eligible"]),
                        "excluded": len(excluded), "by_class": dict(counts)}}


def eligible_symbols(symbols, ref, n=None, strategy_classes=EQUITY_STRATEGY_CLASSES):
    """Filter a candidate list (e.g. the top traded symbols) to the eligible classes, in order. -> (kept, {dropped: why})."""
    kept, dropped = [], {}
    for s in symbols:
        e = classify_symbol(s, ref)
        if e["class"] in strategy_classes:
            kept.append(s)
            if n is not None and len(kept) >= n:
                break
        else:
            dropped[s] = "%s: %s" % (e["class"], e["reason"])
    return kept, dropped


def text(u):
    s = u["summary"]
    lines = ["universe: %d requested, %d resolved, %d eligible, %d excluded; classes %s (reference %s to %s)" % (
        s["requested"], s["resolved"], s["eligible"], s["excluded"],
        ", ".join("%s %d" % kv for kv in sorted(s["by_class"].items())), u["reference"], u["reference_as_of"])]
    for sym, why in sorted(u["excluded"].items()):
        lines.append("  excluded %s: %s" % (sym, why))
    return "\n".join(lines)
