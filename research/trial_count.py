"""How many trials has this project run? The N for the deflated Sharpe ratio (fix plan, step 0.3 and B8).

    python research/trial_count.py            # writes research/TRIALS.md and research/trials.json
    python research/trial_count.py --check    # exit 1 if the committed files differ from a fresh count

A TRIAL is one rule set whose performance was looked at. Counted:
  * from research/experiments.jsonl (hash chained): every strategy key (id@version) with a reference, development,
    validation, holdout or exploratory record. Its trials = the largest grid it was run with ("variants"), at least 1.
    A key with only "not_testable" records was never looked at: 0.
  * revisions (revision_development / revision_validation) re-run the SAME rules on corrected data: no new trial.
  * OFF_CHAIN below: runs that looked at performance outside the chain, each with its source file.

Known gaps, so the count is a LOWER BOUND:
  * the skill pack's earlier Yahoo backtests (research/RERUN_PHASE1C.md and before) are not itemised;
  * variants are correlated, so the effective number of independent trials is smaller. B8 estimates it.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOOKED = ("reference", "development", "validation", "holdout", "exploratory")
REVISIONS = ("revision_development", "revision_validation")

# (label, trials, source): runs outside the experiment chain that looked at performance.
NEWS_VARIANTS = ("B_material_news", "C_earnings", "C_deals", "C_legal_regulatory", "C_management",
                 "C_market_commentary", "C_other")
INTRADAY_KOTAK = ("intraday_orb", "intraday_orb_volume", "intraday_vwap_reclaim", "orb_15m", "vwap_reclaim",
                  "intraday_mean_reversion")          # gap_and_go is in the chain (E00334)


def off_chain(root=ROOT):
    out = []
    name = "intraday_relative_strength_2026-12-21.json"
    if (root / "reports" / name).is_file():
        out.append({"label": "intraday relative-strength continuation (fixed rule)", "trials": 1, "source": "research/reports/" + name})
    for name, label in (("index_trend_2026-12-17.json", "index trend"),
                        ("dual_momentum_2026-12-17.json", "equity and gold rotation")):
        if (root / "reports" / name).is_file():
            out.append({"label": label, "trials": 1, "source": "research/reports/" + name})
    news_files = sorted((root / "batch3").glob("news_aware_results*.json"))
    if news_files:
        seen = set()
        for news in news_files:
            strategies = json.loads(news.read_text(encoding="utf-8"))["strategies"]
            seen.update((sid, variant) for sid, rows in strategies.items() for variant in rows
                        if variant in NEWS_VARIANTS)
        n = len(seen)
        out.append({"label": "news-aware filter variants (A is the baseline, already counted)", "trials": n,
                    "source": "research/batch3/news_aware_results_legacy_git_head.json" if len(news_files) > 1
                              else "research/batch3/news_aware_results.json"})
    out.append({"label": "intraday strategies on Kotak 5-minute bars, 2024-11 to 2026-11 (gap_and_go is E00334)",
                "trials": len(INTRADAY_KOTAK),
                "source": "docs/completion/INTRADAY_KOTAK_BACKTEST_2026-11-16.md"})
    for sid in ("mom2_plain", "mom2_high52", "mom2_lowvol"):
        for suffix, label in (("_sector_sensitivity_2026-12-16.json", "sector cap sensitivity"),
                              ("_position_cap_2_5_research.json", "position cap sensitivity"),
                              ("_public_event_guards_2026-12-17.json", "public event guards"),
                              ("_public_event_guards_v2_2026-12-17.json", "public event guards v2"),
                              ("_public_event_guards_v2_monthly_streak_2026-12-17.json", "monthly portfolio streak"),
                              ("_public_event_guards_v3_monthly_streak_2026-12-17.json", "monthly streak and event guards v3"),
                              ("_public_event_guards_v4_monthly_streak_2026-12-17.json", "monthly streak and event guards v4")):
            name = sid + suffix
            if (root / "reports" / name).is_file():
                out.append({"label": sid + " " + label, "trials": 1, "source": "research/reports/" + name})
    return out


def count(root=ROOT):
    recs = [json.loads(line) for line in (root / "experiments.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    kinds = defaultdict(lambda: defaultdict(int))
    variants = defaultdict(int)
    for r in recs:
        k = r.get("strategy")
        if not k:
            continue
        kinds[k][r["kind"]] += 1
        if r["kind"] in LOOKED:
            variants[k] = max(variants[k], int(r.get("variants") or 1))
    rows = []
    for k in sorted(kinds):
        looked = any(kinds[k].get(x) for x in LOOKED)
        rows.append({"strategy": k, "trials": variants[k] if looked else 0,
                     "records": dict(sorted(kinds[k].items())),
                     "revision_reruns": sum(kinds[k].get(x, 0) for x in REVISIONS)})
    chain = sum(r["trials"] for r in rows)
    extra = off_chain(root)
    families = sorted({r["strategy"].split("@")[0] for r in rows if r["trials"]})
    return {"records": len(recs), "last_record": recs[-1]["id"] if recs else None,
            "chain_trials": chain, "off_chain": extra, "off_chain_trials": sum(x["trials"] for x in extra),
            "total_trials": chain + sum(x["trials"] for x in extra),
            "strategy_keys_looked_at": sum(1 for r in rows if r["trials"]), "strategy_families": len(families),
            "families": families, "by_strategy": rows}


def render(c):
    lines = [
        "# Trials run so far",
        "",
        "Generated by `python research/trial_count.py` from `research/experiments.jsonl` (%d records, to %s) and the "
        "off-chain runs listed below. **This is a lower bound**: see the script's docstring." % (c["records"], c["last_record"]),
        "",
        "| measure | count |",
        "| --- | --- |",
        "| trials in the experiment chain | %d |" % c["chain_trials"],
        "| trials outside the chain | %d |" % c["off_chain_trials"],
        "| **total trials (N for the deflated Sharpe ratio)** | **%d** |" % c["total_trials"],
        "| strategy versions looked at | %d |" % c["strategy_keys_looked_at"],
        "| strategy families | %d |" % c["strategy_families"],
        "",
        "Counting rules:",
        "",
        "* a strategy version's trials = the largest parameter grid it was run with (at least 1);",
        "* a version with only `not_testable` records was never looked at: 0;",
        "* revisions re-run the same rules on corrected data and add no trial (shown for information).",
        "",
        "## Outside the chain",
        "",
        "| run | trials | source |",
        "| --- | --- | --- |",
    ]
    lines += ["| %s | %d | `%s` |" % (x["label"], x["trials"], x["source"]) for x in c["off_chain"]]
    lines += ["", "## By strategy version", "", "| strategy | trials | revision re-runs | records |", "| --- | --- | --- | --- |"]
    for r in c["by_strategy"]:
        lines.append("| %s | %d | %d | %s |" % (r["strategy"], r["trials"], r["revision_reruns"],
                                               ", ".join("%s %d" % kv for kv in r["records"].items())))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    c = count()
    md, js = render(c), json.dumps(c, indent=1, sort_keys=True) + "\n"
    mdp, jsp = ROOT / "TRIALS.md", ROOT / "trials.json"
    if a.check:
        same = (mdp.exists() and mdp.read_text(encoding="utf-8") == md
                and jsp.exists() and jsp.read_text(encoding="utf-8") == js)
        print("TRIALS.md up to date" if same else "TRIALS.md is stale: run python research/trial_count.py")
        return 0 if same else 1
    mdp.write_text(md, encoding="utf-8", newline="\n")
    jsp.write_text(js, encoding="utf-8", newline="\n")
    print("total trials %d (chain %d, off chain %d); %d strategy versions, %d families" % (
        c["total_trials"], c["chain_trials"], c["off_chain_trials"], c["strategy_keys_looked_at"], c["strategy_families"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
