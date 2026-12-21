"""INDIA QUANT dashboard (read-only).

    streamlit run dashboard/app.py -- --root ../qdata

Every number is labelled with where it comes from: BACKTEST (development period), VALIDATION, HOLDOUT, FORWARD (data after the
holdout, evidence only) or PAPER (the paper broker's ledger). Nothing here can place an order: the dashboard only reads files.
"""

import argparse
import csv
import glob
import gzip
import json
import os
import sqlite3
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from india_quant import safety  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.strategy import registry  # noqa: E402


def _args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.environ.get("INDIA_QUANT_DATA", os.path.join(REPO, "..", "qdata")))
    return ap.parse_known_args()[0]


ROOT = os.path.abspath(_args().root)
st.set_page_config(page_title="INDIA QUANT", layout="wide")


@st.cache_data(ttl=300)
def records():
    return X.read()


def leaderboard(recs):
    rows = []
    for key in sorted(registry.keys()):
        sid = key.split("@")[0]
        mine = [r for r in recs if r["strategy"] == key]
        dev = [r for r in mine if r["kind"] in ("development", "reference", "revision_development")]
        val = [r for r in mine if r["kind"] in ("validation", "revision_validation")]
        hold = [r for r in mine if r["kind"] == "holdout"]
        m = (dev[-1].get("metrics") or {}) if dev else {}
        rows.append({"strategy": key, "kind": registry.REGISTRY[key]().definition.kind, "status": registry.status_for(registry.REGISTRY[key]().definition) or "UNREVIEWED_VERSION",
                     "BACKTEST trades": m.get("trades"), "BACKTEST avg net R": m.get("avg_r_net"), "profit factor": m.get("profit_factor"),
                     "development": dev[-1].get("verdict") if dev else None, "VALIDATION": val[-1].get("verdict") if val else None,
                     "failed validation checks": ", ".join(c["name"] for c in (val[-1].get("checks") or []) if not c["pass"]) if val else "",
                     "HOLDOUT": hold[-1].get("verdict") if hold else None, "trades file": dev[-1].get("trades_file") if dev else None})
    return pd.DataFrame(rows)


def trades_curve(path):
    p = path if os.path.isabs(path) else os.path.join(REPO, path)
    if not os.path.exists(p):
        return None
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    df = pd.DataFrame(rows)
    df["exit_date"] = pd.to_datetime(df["exit_date"])
    df["r_net"] = df["r_net"].astype(float)
    return df.sort_values("exit_date").set_index("exit_date")["r_net"].cumsum()


def paper_equity():
    db = os.path.join(ROOT, "live", "paper.sqlite")
    if not os.path.exists(db):
        return None
    con = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT payload FROM events WHERE kind = 'eod_snapshot' ORDER BY seq").fetchall()
    except sqlite3.Error:
        return None
    finally:
        con.close()
    pts = [json.loads(r[0]) for r in rows]
    pts = [p for p in pts if p.get("equity") is not None]
    return pd.Series({pd.Timestamp(p["date"]): p["equity"] for p in pts}) if pts else None


st.title("INDIA QUANT")
st.info("Legacy research viewer. The redesigned INDIA QUANT terminal is separate.")
st.link_button("Open INDIA QUANT terminal", "http://127.0.0.1:8765", type="primary")
st.caption("Research and paper trading for NSE. Live trading: **%s**. Data root: `%s`." %
           ("ENABLED" if safety.LIVE_TRADING_ENABLED else "disabled", ROOT))
tabs = st.tabs(["Strategies", "Tester validation", "Forward and paper", "Data"])

with tabs[0]:
    recs = records()
    lb = leaderboard(recs)
    st.subheader("Strategy lifecycle")
    st.write("BACKTEST = development period 2020-07 to 2025-10, net of modelled costs. A strategy reaches paper trading only by "
             "passing development, validation and its single holdout look.")
    st.dataframe(lb.drop(columns=["trades file"]), use_container_width=True, hide_index=True)
    st.metric("Historical passing holdouts", int((lb["HOLDOUT"] == "PASS").sum()), help="Historical holdout verdicts, not current release eligibility")
    pick = st.selectbox("BACKTEST cumulative net R", [k for k, f in zip(lb["strategy"], lb["trades file"]) if f])
    if pick:
        curve = trades_curve(lb.set_index("strategy").loc[pick, "trades file"])
        if curve is not None:
            st.caption("BACKTEST, development period, %s: cumulative net R by exit date" % pick)
            st.line_chart(curve)
        else:
            st.info("trades file not found under this data root")

with tabs[1]:
    st.subheader("Can the tester be trusted? (Phase 1, synthetic markets with a known truth)")
    rows = []
    for path in sorted(glob.glob(os.path.join(REPO, "research", "tester_validation", "*results.json"))):
        doc = json.load(open(path, encoding="utf-8"))
        for cid, c in (doc.get("criteria") or {}).items():
            rows.append({"study": doc.get("study", os.path.basename(path)), "criterion": cid, "required": c.get("required"),
                         "passed": c.get("pass"), "commit": (doc.get("git_commit") or "")[:7]})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with tabs[2]:
    rep = os.path.join(ROOT, "live", "reports")
    latest = sorted(glob.glob(os.path.join(rep, "20*.json")))
    if not latest:
        st.info("No daily report yet: python -m india_quant.live daily --root %s" % ROOT)
    else:
        doc = json.load(open(latest[-1], encoding="utf-8"))
        st.subheader("FORWARD tracker, data from %s to %s (evidence only, no status moves)" % (doc["forward_from"], doc["date"]))
        rows = []
        for key, v in doc["forward"].items():
            sm = v.get("summary") or {}
            rows.append({"strategy": key, "status": v.get("status"), "FORWARD closed trades": sm.get("trades"),
                         "FORWARD avg net R": sm.get("avg_r_net"), "FORWARD sum R": sm.get("sum_r_net"),
                         "open now": ", ".join(x["symbol"] for x in v.get("open_positions") or []),
                         "next-session signals": ", ".join(x["symbol"] for x in v.get("next_session_signals") or []),
                         "integrity": "clean" if not any((v.get("integrity") or {}).values()) else json.dumps(v.get("integrity"))})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        p = doc["paper"]
        st.subheader("PAPER account")
        c = st.columns(4)
        c[0].metric("equity (PAPER)", p["status"].get("equity"))
        c[1].metric("realized (PAPER)", p["status"].get("realized"))
        c[2].metric("costs (PAPER)", p["status"].get("costs"))
        c[3].metric("ledger verified", str(p.get("ledger_ok")))
        st.write("Strategies trading: %s" % (", ".join(p["strategies"]) or "none: no strategy is PAPER_APPROVED"))
        eq = paper_equity()
        if eq is not None and len(eq) > 1:
            st.caption("PAPER equity at each close")
            st.line_chart(eq)

with tabs[3]:
    comp = os.path.join(ROOT, "reports", "completeness.md")
    st.subheader("NSE end-of-day data")
    st.markdown(open(comp, encoding="utf-8").read() if os.path.exists(comp) else "no completeness report under this root")
