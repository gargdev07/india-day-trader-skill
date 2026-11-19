"""The common strategy interface.

A strategy is a Definition (what it is, written down and versioned) plus code
that turns bars into Signals and Signals into an exit plan. The engine in
sim.py does the rest (fills, stops, costs, sizing), the same way for every
strategy, so strategies cannot differ in how they are tested.

Contract (checked by tests):
  - signals(i) may read bars 0..i only; the trade is entered at the NEXT bar's
    open (daily) or at bar i's close (intraday, as the live entry timer does).
  - a Definition's fingerprint covers everything that defines the rules
    (id, version, params, rules, timeframe). Changing any of it without a new
    version fails tests/test_strategy.py against research/strategy_lock.json.
"""

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

TIMEFRAMES = ("daily", "intraday_5m")
KINDS = ("per_stock", "cross_sectional", "intraday", "futures", "options")
STATUSES = ("RESEARCH", "BACKTESTED", "VALIDATION", "PAPER_APPROVED", "PAPER_ACTIVE", "SUSPENDED", "REJECTED")


@dataclass(frozen=True)
class Definition:
    id: str
    version: str
    name: str
    hypothesis: str
    source: str                      # where the idea comes from (paper, book, practitioner rule, this repo)
    kind: str                        # per_stock, cross_sectional or intraday
    timeframe: str
    universe: str                    # e.g. "NSE EQ stocks in the Nifty 50 / Next 50 lists"
    required_data: Tuple[str, ...]
    params: Tuple[Tuple[str, Any], ...]   # ordered (name, value) pairs; frozen so they cannot drift
    entry: str
    exit: str
    stop: str
    sizing: str = "risk per trade / stop distance, whole shares, position cap (trader-budget rules)"
    time_rules: str = ""
    risks: str = ""
    direction: str = "long"
    data_status: str = "testable"    # testable, or the reason it is not (e.g. "NOT TESTABLE: no sector history")

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError("%s: kind must be one of %s" % (self.id, KINDS))
        if self.timeframe not in TIMEFRAMES:
            raise ValueError("%s: timeframe must be one of %s" % (self.id, TIMEFRAMES))
        if not self.hypothesis or not self.entry or not self.exit or not self.stop:
            raise ValueError("%s: hypothesis, entry, exit and stop must all be written down" % self.id)

    @property
    def p(self) -> Dict[str, Any]:
        return dict(self.params)

    def fingerprint(self) -> str:
        """sha256 of the rule-defining fields, in canonical JSON."""
        core = {k: v for k, v in asdict(self).items()
                if k in ("id", "version", "kind", "timeframe", "params", "entry", "exit", "stop", "direction",
                         "time_rules")}
        return hashlib.sha256(json.dumps(core, sort_keys=True, default=str).encode()).hexdigest()

    def key(self) -> str:
        return "%s@%s" % (self.id, self.version)


@dataclass
class Signal:
    """One structured signal: everything needed to audit why and when it fired."""
    strategy_id: str
    strategy_version: str
    instrument: str
    timestamp: Any                   # the bar the signal fired on (date or datetime, IST)
    direction: str
    reference_price: float           # the signal bar's close
    stop_distance: float             # rupees per share below the entry
    target_r: Optional[float]        # target in multiples of the risk, or None (exit by rule/time)
    reason: str
    features: Dict[str, Any] = field(default_factory=dict)
    market_regime: Optional[str] = None
    expires: Any = None              # the last bar at which the entry may still be taken
    quantity_proposal: Optional[int] = None   # set by sizing, never by the strategy

    def to_dict(self):
        d = asdict(self)
        d["timestamp"] = str(self.timestamp)
        d["expires"] = None if self.expires is None else str(self.expires)
        return d


@dataclass(frozen=True)
class ExitPlan:
    """How the engine manages a position after entry. All optional except the stop."""
    stop_distance: float
    target_r: Optional[float] = None
    max_bars: Optional[int] = None                       # time exit at the close of this many bars
    exit_fn: Optional[Callable[[int], bool]] = None      # True at bar j's close -> sell at bar j+1's open
    hard_exit_index: Optional[int] = None                # sell at this bar's open (rebalance)
    stop_active: bool = True                             # False: no stop at all (momentum v2); stop_distance is R only
    nominal_risk_pct: Optional[float] = None             # with stop_active False: 1 R = this share of the entry price


class Strategy:
    """Base class. Subclasses set DEFINITION and implement the hooks for their kind."""
    DEFINITION: Definition = None

    @property
    def definition(self) -> Definition:
        return self.DEFINITION

    # per_stock and intraday
    def prepare(self, bars: List[dict], context: dict) -> dict:
        """Feature series for one instrument (causal)."""
        return {}

    def signal_at(self, i: int, bars: List[dict], f: dict, context: dict) -> Optional[Signal]:
        """A signal from bars 0..i, or None."""
        return None

    def exit_plan(self, i: int, bars: List[dict], f: dict, context: dict) -> ExitPlan:
        raise NotImplementedError

    # cross_sectional
    def rebalance_dates(self, calendar: List[Any]) -> List[Any]:
        return []

    def select(self, date, snapshot: Dict[str, Tuple[int, List[dict], dict]], context: dict) -> List[Signal]:
        """snapshot = {symbol: (index of `date` in its bars, bars, features)} -> signals for that rebalance."""
        return []

    def _signal(self, sym, bars, i, stop_distance, target_r, reason, features, regime=None):
        d = self.DEFINITION
        return Signal(d.id, d.version, sym, bars[i].get("d", bars[i].get("t")), d.direction, bars[i]["c"],
                      stop_distance, target_r, reason, features, regime,
                      bars[i + 1].get("d", bars[i + 1].get("t")) if i + 1 < len(bars) else None)
