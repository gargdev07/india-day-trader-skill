"""The canonical news event. One event per real-world announcement, whatever number of sources carried it.

Times are IST and kept apart:
  published_at    when the source says it was published (the exchange's dissemination time for a filing)
  first_seen_at   when THIS system first received it: the only time a decision may use it from (no look-ahead)
  updated_at      the last time a source updated or a later item superseded it
"""

import hashlib
import re
from dataclasses import asdict, dataclass, field
from typing import List, Optional

from . import PROCESSING_VERSION

CATEGORIES = (
    "quarterly_results", "earnings_guidance", "management_change", "merger_acquisition", "fundraising_dilution",
    "order_contract", "regulatory_action", "sebi_announcement", "rbi_announcement", "corporate_governance",
    "fraud_investigation", "credit_rating", "dividend_buyback", "block_bulk_deal", "insider_transaction",
    "board_meeting_scheduled", "sector_development", "macroeconomic", "geopolitical", "market_wide_risk",
    "routine_disclosure", "unclassified")

SCOPES = ("company", "sector", "market")


def norm_text(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (s or "").lower())).strip()


def event_id(source, ref, headline, published_at):
    """Stable across restarts and re-polls: the source's own reference when it has one, else headline + time."""
    basis = ref or "%s|%s" % (norm_text(headline), published_at)
    return "N" + hashlib.sha256(("%s|%s" % (source, basis)).encode()).hexdigest()[:20]


@dataclass
class RawItem:
    """What a source adapter returns, before any interpretation."""
    source: str
    headline: str
    published_at: Optional[str]            # IST ISO, or None when the source gives no parsable time
    received_at: str                       # IST ISO: when this process fetched it
    ref: Optional[str] = None              # the source's link / id
    body: str = ""
    company: Optional[str] = None          # the company name the source names (exchange filings)
    subject: Optional[str] = None
    raw: dict = field(default_factory=dict)


@dataclass
class NewsEvent:
    event_id: str
    source: str
    headline: str
    ref: Optional[str]
    published_at: Optional[str]
    first_seen_at: str
    updated_at: str
    category: str = "unclassified"
    scope: str = "company"                 # company / sector / market
    symbols: List[str] = field(default_factory=list)
    isins: List[str] = field(default_factory=list)
    sectors: List[str] = field(default_factory=list)
    indices: List[str] = field(default_factory=list)
    entity_status: str = "unresolved"      # resolved / ambiguous / unresolved / not_applicable
    entity_candidates: List[str] = field(default_factory=list)
    sentiment: float = 0.0                 # -1..1, a heuristic: NEVER ground truth
    severity: int = 1                      # 1 routine .. 5 critical
    credibility: float = 0.5               # the source's standing (primary exchange / regulator = 1.0)
    novelty: float = 1.0                   # 1.0 new; lower when it repeats an earlier event
    relevance: float = 0.0                 # how directly it bears on the named instruments (0..1)
    confidence: float = 0.0                # the classifier's confidence in its category
    expires_at: Optional[str] = None       # after this, it no longer restricts anything
    scheduled_for: Optional[str] = None    # a scheduled event's own time (a board meeting date)
    sources: List[str] = field(default_factory=list)      # every source that carried it
    supersedes: Optional[str] = None       # the event this one corrects or replaces
    superseded_by: Optional[str] = None
    synthetic: bool = False                # True for test fixtures: never evidence of anything
    rule: Optional[str] = None             # the classification rule that fired
    processing_version: str = PROCESSING_VERSION
    provenance: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in known})
