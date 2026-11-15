"""The classified instrument universe (india_quant.broker.universe) and its use by the scrip master, the recorder's meta,
the runtime and the intraday strategies."""

import datetime as _dt
import json
import tempfile
from pathlib import Path

import pytest

from india_quant.broker import universe as U
from india_quant.broker.feed import InstrumentRef
from india_quant.broker.kotak import instruments as I
from india_quant.intraday import strategies as S
from india_quant.intraday.runtime import InstrumentMaster

D = _dt.date
# real ISINs (NSDL check digits) for the listings these tests stand on
ROWS = [
    {"symbol": "RELIANCE", "series": "EQ", "isins": "INE002A01018", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "HDFCBANK", "series": "EQ", "isins": "INE040A01026", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "LIQUIDBEES", "series": "EQ", "isins": "INF732E01037", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "GOLDBEES", "series": "EQ", "isins": "INF204KB17I5|INF732E01102", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "RELIANCE", "series": "BL", "isins": "INE002A01018", "first": D(2017, 3, 27), "last": D(2026, 10, 8)},
    {"symbol": "OLDCO", "series": "EQ", "isins": "INE002A01018", "first": D(2016, 1, 1), "last": D(2021, 6, 8)},
    {"symbol": "T2TCO", "series": "BE", "isins": "INE040A01026", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "SMECO", "series": "SM", "isins": "INE040A01026", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "MIXED", "series": "EQ", "isins": "INE002A01018|INF732E01037", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "NOISIN", "series": "EQ", "isins": "", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
    {"symbol": "BADISIN", "series": "EQ", "isins": "INE002A01019", "first": D(2016, 1, 1), "last": D(2026, 11, 13)},
]


@pytest.fixture
def ref():
    return U.Reference(ROWS)


def test_isin_check_digit():
    assert U.valid_isin("INE002A01018") and U.valid_isin("INF732E01037") and U.valid_isin("INF204KB17I5")
    for bad in ("INE002A01019", "DUMMY", "", None, "ine002a01018", "US0378331005", "INE002A0101"):
        assert not U.valid_isin(bad)


@pytest.mark.parametrize("series,isin,cls", [
    ("EQ", "INE002A01018", U.EQUITY), ("EQ", "INF732E01037", U.ETF), ("BE", "INE040A01026", U.TRADE_FOR_TRADE),
    ("BZ", "INE040A01026", U.TRADE_FOR_TRADE), ("SM", "INE040A01026", U.SME), ("ST", "INE040A01026", U.SME),
    ("RR", "INE040A01026", U.REIT), ("IV", "INE040A01026", U.INVIT), ("N1", "INE040A01026", U.DEBT),
    ("EQ", "", U.UNKNOWN), ("", "INE002A01018", U.UNKNOWN), ("EQ", "INE002A01019", U.UNKNOWN)])
def test_classify_cash(series, isin, cls):
    assert U.classify_cash(series, isin)[0] == cls


def test_classify_derivatives():
    assert U.classify_fo({"pOptionType": "XX"})[0] == U.FUTURE
    assert U.classify_fo({"pOptionType": "ce"})[0] == U.OPTION
    assert U.classify_fo({"pOptionType": "PE"})[0] == U.OPTION
    assert U.classify_fo({"pOptionType": ""})[0] == U.UNKNOWN


def test_representative_symbols(ref):
    c = lambda s: U.classify_symbol(s, ref)["class"]
    assert c("RELIANCE") == c("HDFCBANK") == U.EQUITY
    assert c("LIQUIDBEES") == U.ETF and c("GOLDBEES") == U.ETF          # GOLDBEES changed ISIN: both INF, still an ETF
    assert c("T2TCO") == U.UNKNOWN                                       # not listed in EQ at all
    assert "series BE" in U.classify_symbol("T2TCO", ref)["reason"]
    assert c("OLDCO") == U.UNKNOWN and "last traded" in U.classify_symbol("OLDCO", ref)["reason"]
    assert c("MIXED") == U.UNKNOWN and "disagree" in U.classify_symbol("MIXED", ref)["reason"]
    assert c("NOISIN") == U.UNKNOWN and c("BADISIN") == U.UNKNOWN and c("NOSUCH") == U.UNKNOWN
    assert U.classify_symbol("RELIANCE", None)["class"] == U.UNKNOWN    # no reference: nothing is a stock


def test_broker_isin_must_agree(ref):
    assert U.classify_symbol("RELIANCE", ref, broker_isin="INE002A01018")["class"] == U.EQUITY
    e = U.classify_symbol("RELIANCE", ref, broker_isin="INE040A01026")
    assert e["class"] == U.UNKNOWN and "not NSE's" in e["reason"]


def test_build_universe_indices_duplicates_and_reasons(ref):
    refs = [InstrumentRef("nse_cm", "2885", "RELIANCE"), InstrumentRef("nse_cm", "1333", "HDFCBANK"),
            InstrumentRef("nse_cm", "11", "LIQUIDBEES"), InstrumentRef("nse_cm", "11", "GOLDBEES"),
            InstrumentRef("nse_fo", "35001", "RELIANCE26NOVFUT")]
    idx = [InstrumentRef("nse_cm", "Nifty 50", "NIFTY 50"), InstrumentRef("nse_cm", "Nifty Bank", "NIFTY BANK")]
    u = U.build(["RELIANCE", "HDFCBANK", "LIQUIDBEES", "GOLDBEES", "RELIANCE26NOVFUT", "MISSING"], refs,
                {"MISSING": "not in the scrip master"}, ref, idx)
    ins = u["instruments"]
    assert u["eligible"] == ["HDFCBANK", "RELIANCE"]
    assert "token nse_cm|11 is shared by GOLDBEES, LIQUIDBEES" in ins["nse_cm|11"]["reason"]
    assert ins["nse_fo|35001"]["class"] == U.UNKNOWN and not ins["nse_fo|35001"]["eligible"]
    for k in ("nse_cm|Nifty 50", "nse_cm|Nifty Bank"):
        assert ins[k]["class"] == U.INDEX and not ins[k]["orderable"] and not ins[k]["eligible"]
    assert set(u["excluded"]) == {"GOLDBEES", "LIQUIDBEES", "MISSING", "RELIANCE26NOVFUT"}   # both sharers excluded
    assert all(u["excluded"].values())                                            # every exclusion says why
    assert "excluded MISSING" in U.text(u)


def test_eligible_symbols_skips_etfs(ref):
    kept, dropped = U.eligible_symbols(["LIQUIDBEES", "RELIANCE", "GOLDBEES", "HDFCBANK", "OLDCO"], ref, n=2)
    assert kept == ["RELIANCE", "HDFCBANK"] and set(dropped) == {"LIQUIDBEES", "GOLDBEES"}


def _scrip(rows, head="pSymbol,pExchSeg,pTrdSymbol,pSymbolName,pGroup,pISIN"):
    p = Path(tempfile.mkdtemp()) / "nse_cm-v1.csv"
    p.write_text(head + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return p


def test_scrip_master_malformed_ambiguous_and_details():
    p = _scrip(["2885,nse_cm,RELIANCE-EQ,RELIANCE,EQ,INE002A01018", "x1,nse_cm,BADTOK-EQ,BADTOK,EQ,",
                "1,nse_cm,TWICE-EQ,TWICE,EQ,", "2,nse_cm,TWICE-EQ,TWICE,EQ,", "0,nse_cm,ZERO-EQ,ZERO,EQ,",
                "5,nse_fo,RELIANCE-EQ,RELIANCE,EQ,"])
    details = {}
    refs, problems = I.resolve(p, ["RELIANCE", "BADTOK", "TWICE", "ZERO", "ABSENT"], details=details)
    assert [r.key for r in refs] == ["nse_cm|2885"] and details["RELIANCE"]["pISIN"] == "INE002A01018"
    assert "malformed" in problems["BADTOK"] and "malformed" in problems["ZERO"]
    assert "ambiguous" in problems["TWICE"] and "not in the scrip master" in problems["ABSENT"]


def test_scrip_master_changed_columns_refused():
    p = _scrip(["2885,RELIANCE-EQ"], head="token,tradingSymbol")
    with pytest.raises(I.ScripMasterError, match="no pSymbol column"):
        I.resolve(p, ["RELIANCE"])


def test_master_and_strategy_eligibility():
    m = InstrumentMaster(symbols={"nse_cm|2885": "RELIANCE", "nse_cm|11": "LIQUIDBEES", "nse_cm|7": "NEWCO"})
    m.add_meta({"indices": [{"key": "nse_cm|Nifty 50", "symbol": "NIFTY 50"}],
                "universe": {"nse_cm|2885": {"symbol": "RELIANCE", "class": "EQUITY", "reason": "ok"},
                             "nse_cm|11": {"symbol": "LIQUIDBEES", "class": "ETF", "reason": "INF"}}})
    assert m.instrument_class("RELIANCE") == "EQUITY" and m.instrument_class("LIQUIDBEES") == "ETF"
    assert m.instrument_class("NIFTY 50") == "INDEX" and m.instrument_class("NEWCO") == "UNKNOWN"
    m.add_universe({"x": {"symbol": "RELIANCE", "class": "ETF"}})          # contradicting classification -> UNKNOWN
    assert m.instrument_class("RELIANCE") == "UNKNOWN"

    s = S.IntradayOpeningRange({"id": "orb", "timeframe": "5m"})
    assert not s.eligible("RELIANCE")                                       # no universe supplied: nothing trades
    s.classes_of = {"RELIANCE": "EQUITY", "LIQUIDBEES": "ETF"}.get
    assert s.eligible("RELIANCE") and not s.eligible("LIQUIDBEES") and not s.eligible("NIFTY 50")
    etf = S.IntradayOpeningRange({"id": "e", "timeframe": "5m", "instrument_classes": ["ETF"]})
    etf.classes_of = {"LIQUIDBEES": "ETF"}.get
    assert etf.eligible("LIQUIDBEES")                                       # only when a strategy says so

    from india_quant.engine.models import MarketEvent
    t = _dt.datetime(2026, 11, 16, 9, 20, tzinfo=_dt.timezone(_dt.timedelta(hours=5, minutes=30)))
    ev = MarketEvent("C|5m|LIQUIDBEES|%s" % t.isoformat(), "replay", "LIQUIDBEES", "CANDLE", t, 100.0, 10, open=99.0,
                     high=101.0, low=98.0, timeframe="5m")
    assert s.observe(ev) is None                                            # an ETF candle never reaches it


def test_recorder_meta_carries_universe(tmp_path):
    from india_quant.broker.kotak.recorder import Recorder
    import tests.test_market_feed as T
    u = U.build(["RELIANCE"], [T.REL], {}, U.Reference(ROWS))
    rec = Recorder(tmp_path, T.ok_login()[0], [T.REL], universe=u)
    assert rec.universe is u


@pytest.mark.skipif(not (Path(__file__).resolve().parents[1].parent / "qdata" / "processed" / "instruments_cash.parquet").exists(),
                    reason="no local qdata")
def test_real_reference_classifies_the_named_instruments():
    ref = U.Reference.from_qdata(Path(__file__).resolve().parents[1].parent / "qdata")
    c = lambda s: U.classify_symbol(s, ref)["class"]
    assert c("RELIANCE") == c("HDFCBANK") == c("INFY") == U.EQUITY
    assert c("LIQUIDBEES") == c("NIFTYBEES") == c("GOLDBEES") == U.ETF
    # NIFTY / BANKNIFTY are indices, not cash listings: they are not EQ symbols, so never classified as a stock
    assert c("NIFTY") == U.UNKNOWN and c("BANKNIFTY") == U.UNKNOWN
