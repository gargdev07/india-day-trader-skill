"""Deterministic, versioned classification. The first rule whose pattern matches decides; every event records the rule
id that fired and a confidence. No model, no network.

Severity (1 routine .. 5 critical) measures how much an event can move or disrupt trading in the named instruments.
Sentiment (-1..1) is a crude lexical tone, recorded for research only: it is NEVER used as a trade direction and never
closes a position. Relevance is separate: how directly the event concerns the instrument (an exchange filing BY the
company is 1.0; a headline that merely mentions it is lower).
"""

import re

from . import PROCESSING_VERSION

# (rule id, category, severity, decay hours, compiled pattern). Order matters: specific and severe first.
RULES = [
    ("R01", "fraud_investigation", 5, 72, r"\b(fraud|forensic audit|raid|search and seizure|enforcement directorate|cbi |"
                                           r"sfio|investigation|misappropriat|whistle.?blower|default(ed)? on|insolvency|ibc|"
                                           r"nclt admit)"),
    ("R02", "regulatory_action", 4, 48, r"\b(sebi order|show cause|penalty|suspension of trading|trading suspended|"
                                         r"debarred|regulatory action|adjudication|settlement order|ban(ned)? )"),
    ("R03", "credit_rating", 3, 48, r"\b(credit rating|rating (action|revised|reaffirmed|downgrade|upgrade)|crisil|icra|care ratings|"
                                     r"india ratings|downgrade|upgrade)"),
    ("R04", "quarterly_results", 4, 24, r"\b(financial results|unaudited|audited results|quarterly results|results for the "
                                         r"(quarter|half year|year)|outcome of board meeting.*results)"),
    ("R05", "board_meeting_scheduled", 3, 0, r"\b(board meeting|meeting of the board)"),
    ("R06", "earnings_guidance", 3, 24, r"\b(guidance|outlook|business update|investor presentation|earnings call|"
                                         r"analyst(s)? meet|conference call)"),
    ("R07", "management_change", 3, 24, r"\b(resignation|appointment|cessation|managing director|chief executive|ceo|cfo|"
                                          r"key managerial|change in (management|director))"),
    ("R08", "merger_acquisition", 4, 48, r"\b(acquisition|acquire|merger|amalgamation|demerger|scheme of arrangement|"
                                          r"takeover|open offer|stake (sale|purchase))"),
    ("R09", "fundraising_dilution", 3, 48, r"\b(qip|qualified institutions placement|preferential (issue|allotment)|rights issue|"
                                            r"fund raising|raising of funds|allotment of (equity|warrants)|ofs|offer for sale|"
                                            r"esop|convertible)"),
    ("R10", "order_contract", 3, 24, r"\b(order (win|received|inflow)|bags? (an )?order|awarded|letter of (award|intent)|"
                                      r"contract (win|award)|receipt of order|work order)"),
    ("R11", "dividend_buyback", 2, 24, r"\b(dividend|buy.?back|bonus issue|stock split|sub.?division|record date)"),
    ("R12", "block_bulk_deal", 2, 24, r"\b(block deal|bulk deal)"),
    ("R13", "insider_transaction", 2, 24, r"\b(insider trading|sast|reg(ulation)? 29|reg(ulation)? 7|pledge|"
                                           r"encumbrance|disclosure under)"),
    ("R14", "corporate_governance", 3, 48, r"\b(auditor|statutory auditor|qualified opinion|related party|governance)"),
    ("R15", "rbi_announcement", 3, 24, r"\b(monetary policy|repo rate|policy rate|crr|slr|rbi (imposes|cancels)|"
                                        r"reserve bank)"),
    ("R16", "macroeconomic", 3, 24, r"\b(gdp|inflation|cpi|wpi|iip|trade deficit|fiscal deficit|gst collection|pmi)"),
    ("R17", "geopolitical", 4, 24, r"\b(war|sanction|military|terror|border clash|ceasefire)"),
    ("R18", "market_wide_risk", 5, 6, r"\b(market.?wide circuit|trading halt|exchange outage|market closed|"
                                       r"technical glitch|circuit breaker)"),
    ("R19", "sebi_announcement", 2, 24, r"\b(circular|consultation paper|sebi (board|notifies|amends)|regulations, 20)"),
    ("R20", "routine_disclosure", 1, 0, r"\b(newspaper (publication|advertisement)|trading window|closure of trading window|"
                                         r"certificate under|compliance certificate|loss of share certificate|"
                                         r"duplicate share|intimation|clarification|updates?)"),
]
COMPILED = [(rid, cat, sev, hrs, re.compile(p, re.I)) for rid, cat, sev, hrs, p in RULES]

POS = ("wins", "bags", "awarded", "record", "growth", "rises", "upgrade", "approval", "approved", "profit up", "surge",
       "beats", "expansion")
NEG = ("loss", "decline", "falls", "downgrade", "penalty", "fraud", "default", "resign", "suspension", "probe", "raid",
       "cut", "misses", "weak", "plunge", "investigation")

SOURCE_SCOPE = {"rbi_press": "market", "sebi": "market"}
# the categories that can be market-wide; a regulator item about a named company is company scope
MARKET_CATEGORIES = ("rbi_announcement", "sebi_announcement", "macroeconomic", "geopolitical", "market_wide_risk")


def _match(t):
    for rid, cat, sev, hrs, pat in COMPILED:
        if pat.search(t):
            return rid, cat, sev, hrs
    return None


def classify(text, source=None, body=""):
    """-> {category, severity, decay_hours, rule, confidence, sentiment}. The headline / subject decides; the body is
    read only when they match nothing, and then with lower confidence and severity at most 3 (boilerplate in a body
    must never make an event severe)."""
    t = (text or "").lower()
    m = _match(t)
    if m:
        rid, cat, sev, hrs = m
        conf = 0.9 if rid != "R20" else 0.6
    else:
        m = _match((body or "").lower()) if body else None
        if m:
            rid, cat, sev, hrs = m
            rid, sev, conf = rid + "b", min(sev, 3), 0.4
        else:
            rid, cat, sev, hrs, conf = None, "unclassified", 2, 24, 0.0
    if source == "rbi_press" and cat in ("unclassified", "routine_disclosure", "sebi_announcement"):
        rid, cat, sev, hrs, conf = "R15s", "rbi_announcement", 2, 24, 0.5
    if source == "sebi" and cat in ("unclassified", "routine_disclosure"):
        rid, cat, sev, hrs, conf = "R19s", "sebi_announcement", 2, 24, 0.5
    if source == "nse_board_meetings":
        rid, cat, sev, hrs, conf = "R05s", "board_meeting_scheduled", 3, 0, 0.95
    pos = sum(1 for w in POS if w in t)
    neg = sum(1 for w in NEG if w in t)
    sentiment = 0.0 if pos == neg else round((pos - neg) / float(pos + neg), 2)
    return {"category": cat, "severity": sev, "decay_hours": hrs, "rule": rid, "confidence": conf, "sentiment": sentiment,
            "version": PROCESSING_VERSION}
