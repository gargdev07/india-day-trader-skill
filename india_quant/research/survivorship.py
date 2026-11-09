"""The survivorship check: is every security that existed in the period among the research data's candidates?

A dataset of survivors looks normal from the inside, so this compares the data with the instrument master: every EQ security the
master shows trading in the period must be a candidate, the stocks considered before the universe filter. With no master the check
fails, because survivorship cannot then be ruled out. See research/tester_validation/PREREGISTRATION_4_survivorship.md.
"""

MAX_SHOWN = 20


def check(ds, lo, hi):
    """-> {clean, reason, missing_total, missing_shown, master_symbols, candidates, ended_symbols}."""
    master = getattr(ds, "master", None)
    if not master:
        return {"clean": False, "reason": "no instrument master: survivorship cannot be ruled out", "missing_total": None,
                "missing_shown": [], "master_symbols": 0, "candidates": len(getattr(ds, "candidates", ()) or ()), "ended_symbols": None}
    expected = {s for s, (first, last) in master.items() if first <= hi and last >= lo}
    candidates = set(getattr(ds, "candidates", ()) or ())
    missing = sorted(expected - candidates)
    ended = sum(1 for s, (first, last) in master.items() if lo <= last < hi)
    return {"clean": not missing, "reason": "%d securities that traded in the period are not in the data" % len(missing) if missing else "",
            "missing_total": len(missing), "missing_shown": missing[:MAX_SHOWN], "master_symbols": len(expected),
            "candidates": len(candidates), "ended_symbols": ended}
