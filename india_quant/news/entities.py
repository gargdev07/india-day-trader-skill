"""Company name / headline -> NSE symbols and ISINs. Exact matching on normalised legal names only: a similar name is
never enough, and a name that fits two companies is AMBIGUOUS (reported with its candidates), never guessed.

Reference data (read only, local):
  * NSE's Nifty 500 list in qdata (company name, industry, symbol, ISIN)
  * Kotak's scrip master (pDesc, the exchange's description; pSymbolName; pISIN) when a recorded day has one
  * optional index lists (Nifty 50, Nifty Bank) as NSE publishes them, when present
"""

import csv
import glob
import re
from pathlib import Path

def norm_name(s):
    s = (s or "").lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    changed = True
    while changed:
        changed = False
        for suf in (" limited", " ltd", " the"):
            if s.endswith(suf):
                s = s[: -len(suf)].strip()
                changed = True
    if s.startswith("the "):
        s = s[4:]
    return s


# names in headlines that are institutions, not listed companies (blanked before any company name is matched)
INSTITUTIONS = ("reserve bank of india", "securities and exchange board of india", "government of india",
                "insolvency and bankruptcy board of india", "competition commission of india", "ministry of finance",
                "national stock exchange of india", "bse", "comptroller and auditor general of india",
                "election commission of india", "supreme court of india", "high court")


COMMON_WORDS = {"india", "global", "national", "capital", "finance", "power", "energy", "steel", "metal", "bank",
                "market", "markets", "growth", "limited", "industries", "systems", "trust", "money", "equity", "value",
                "world", "union", "future", "standard", "general", "united", "allied", "prime", "royal", "orient",
                "excel", "ideal", "super", "smart", "match", "shares", "stock", "stocks", "media", "health", "credit"}


class EntityResolver:
    def __init__(self):
        self.by_name = {}            # normalised name -> {symbol}
        self.info = {}               # symbol -> {isin, sector, name, indices}
        self.symbols = set()

    def add(self, name, symbol, isin=None, sector=None):
        symbol = symbol.strip().upper()
        if not symbol:
            return
        self.symbols.add(symbol)
        i = self.info.setdefault(symbol, {"isin": None, "sector": None, "name": None, "indices": []})
        i["isin"] = i["isin"] or (isin or None)
        i["sector"] = i["sector"] or (sector or None)
        i["name"] = i["name"] or name
        for n in {norm_name(name), norm_name(symbol)}:
            if n:
                self.by_name.setdefault(n, set()).add(symbol)

    def add_index(self, index, symbols):
        for s in symbols:
            if s.upper() in self.info and index not in self.info[s.upper()]["indices"]:
                self.info[s.upper()]["indices"].append(index)

    def resolve_company(self, name):
        """-> ("resolved", [symbol]) / ("ambiguous", [candidates]) / ("unresolved", [])."""
        hits = sorted(self.by_name.get(norm_name(name), ()))
        if len(hits) == 1:
            return "resolved", hits
        if len(hits) > 1:
            return "ambiguous", hits
        return "unresolved", []

    def mentions(self, text, max_hits=5):
        """Symbols named in free text (a headline) by a whole-word match of a full normalised company name of at least
        two words, or of the exact NSE symbol written in capitals. Conservative by design:
          * institutions that are not listed companies are blanked first ("Reserve Bank of India" must never be read
            as Bank of India);
          * when one matched name lies inside another matched name, only the longer one counts."""
        norm = " %s " % norm_name(text)
        for phrase in INSTITUTIONS:
            norm = norm.replace(" %s " % phrase, " | ")
        hits = []
        raw = text or ""
        for n, syms in self.by_name.items():
            if len(syms) != 1 or " %s " % n not in norm:
                continue
            if " " not in n:
                # a one-word name ("Infosys") counts only when written as a name (capital first letter), at least
                # five letters long and not a common word
                m = re.search(r"\b(%s)\b" % re.escape(n), raw, re.I)
                if len(n) < 5 or n in COMMON_WORDS or m is None or not m.group(1)[0].isupper():
                    continue
            hits.append((n, next(iter(syms))))
        out = [sym for n, sym in hits if not any(n != m and " %s " % n in " %s " % m for m, _ in hits)]
        for tok in re.findall(r"\b[A-Z][A-Z0-9&-]{2,}\b", text or ""):
            if tok in self.symbols and tok not in ("THE", "AND", "NSE", "BSE", "RBI", "SEBI", "IPO", "GDP", "CPI"):
                out.append(tok)
        return sorted(set(out))[:max_hits]

    @classmethod
    def from_local(cls, qdata=None, feed_home=None, news_home=None):
        r = cls()
        if news_home:                        # NSE's published list of every listed equity (EQUITY_L.csv), full names
            f = Path(news_home) / "reference" / "EQUITY_L.csv"
            if f.exists():
                for row in csv.DictReader(open(f, encoding="utf-8-sig")):
                    row = {k.strip(): (v or "").strip() for k, v in row.items() if k}
                    if row.get("SERIES") in ("EQ", "BE", "BZ", "SM", "ST"):
                        r.add(row.get("NAME OF COMPANY", ""), row.get("SYMBOL", ""), row.get("ISIN NUMBER"))
        if qdata:
            lists = sorted(glob.glob(str(Path(qdata) / "raw" / "nse" / "reference" / "ind_nifty500list_*.csv")))
            if lists:
                for row in csv.DictReader(open(lists[-1], encoding="utf-8-sig")):
                    r.add(row.get("Company Name", ""), row.get("Symbol", ""), row.get("ISIN Code"), row.get("Industry"))
            for index, pat in (("NIFTY 50", "ind_nifty50list_*.csv"), ("NIFTY BANK", "ind_niftybanklist_*.csv")):
                f = sorted(glob.glob(str(Path(qdata) / "raw" / "nse" / "reference" / pat)))
                if f:
                    r.add_index(index, [row.get("Symbol", "") for row in csv.DictReader(open(f[-1], encoding="utf-8-sig"))])
        if feed_home:
            masters = sorted(glob.glob(str(Path(feed_home) / "*" / "instruments" / "nse_cm-v1.csv")))
            if masters:
                from ..broker.kotak.instruments import rows
                for row in rows(masters[-1]):
                    if (row.get("pGroup") or "").upper() == "EQ" and row.get("pSymbolName"):
                        r.add(row.get("pDesc") or row["pSymbolName"], row["pSymbolName"], row.get("pISIN"))
        return r
