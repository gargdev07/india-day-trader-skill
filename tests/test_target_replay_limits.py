import pytest
import datetime as dt

from india_quant.research.target_replay import diagnostic_position_policy, missing_held_marks, replay_limits
from india_quant.research.target_reference import announced_events, event_notices, reconcile_share_actions, share_actions


def test_diagnostic_cap_is_local_to_replay():
    original = replay_limits()
    diagnostic = replay_limits(100)
    assert diagnostic["max_sector_exposure_pct"] == 100
    assert replay_limits()["max_sector_exposure_pct"] == original["max_sector_exposure_pct"]
    assert original["max_sector_exposure_pct"] == 30


@pytest.mark.parametrize("cap", [0, -1, 101, float("nan"), float("inf")])
def test_invalid_diagnostic_cap_is_rejected(cap):
    with pytest.raises(ValueError, match="sector cap"):
        replay_limits(cap)


def test_position_sensitivity_only_tightens_a_copy():
    policy = {"max_position_pct": 10, "max_positions": 10}
    assert diagnostic_position_policy(policy, 2.5) == {"max_position_pct": 2.5, "max_positions": 10}
    assert policy["max_position_pct"] == 10
    for cap in (0, -1, 11, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="position cap"):
            diagnostic_position_policy(policy, cap)


def test_unquoted_holdings_cannot_be_valued_using_stale_prices():
    assert missing_held_marks({"AAA": {}, "BBB": {}, "CCC": {}},
                              {"AAA": {"close": 10}, "CCC": {"close": None}}) == ["BBB", "CCC"]


def test_public_event_guards_use_only_notices_before_the_session():
    notices = event_notices()
    assert "HEXAWARE" not in announced_events(dt.date(2020, 10, 19), notices)
    assert "HEXAWARE" in announced_events(dt.date(2020, 10, 20), notices)
    assert "NDL" not in announced_events(dt.date(2022, 2, 23), notices)
    assert "NDL" in announced_events(dt.date(2022, 2, 24), notices)
    assert "APLAPOLLO" not in announced_events(dt.date(2021, 9, 1), notices)
    strict = event_notices(2)
    assert "APLAPOLLO" not in announced_events(dt.date(2021, 8, 23), strict)
    assert "APLAPOLLO" in announced_events(dt.date(2021, 8, 24), strict)


def test_aarti_drugs_bonus_reference():
    action = share_actions()[(dt.date(2020, 9, 30), "AARTIDRUGS")]
    assert (action["kind"], action["isin"], action["new_shares"], action["per_shares"]) == (
        "bonus", "INE767A01016", 3, 1)
    assert action["tradable_from"] == "2020-10-12"


def test_laurus_split_reference():
    action = share_actions()[(dt.date(2020, 9, 29), "LAURUSLABS")]
    assert (action["kind"], action["new_shares"], action["per_shares"]) == ("split", 5, 1)
    assert action["old_isin"] == "INE947Q01010" and action["isin"] == "INE947Q01028"


def test_iex_bonus_reference():
    action = share_actions()[(dt.date(2021, 12, 3), "IEX")]
    assert (action["kind"], action["isin"], action["new_shares"], action["per_shares"]) == (
        "bonus", "INE022Q01020", 2, 1)
    assert action["tradable_from"] == "2021-12-13"


def test_unverified_action_blocks_all_adjustments():
    day = dt.date(2022, 3, 24)

    class Broker:
        def record_cash_share_adjustment(self, *args):
            pytest.fail("no adjustments may be applied when an event is unresolved")

    action = {"kind": "bonus", "isin": "NEW", "new_shares": 2, "per_shares": 1}
    assert reconcile_share_actions(Broker(), day, None, {"AAA": {"qty": 10}, "BBB": {"qty": 5}},
                                   {"AAA", "BBB"}, {"AAA": {"isin": "NEW"}}, {(day, "AAA"): action}) == ["BBB"]


@pytest.mark.parametrize("kind,ratio,expected_extra", [("split", 5, 40), ("bonus", 3, 30)])
def test_share_adjustment_distinguishes_split_and_bonus(kind, ratio, expected_extra):
    day = dt.date(2020, 9, 30)
    action = {"kind": kind, "isin": "NEW", "old_isin": "OLD", "new_shares": ratio, "per_shares": 1}

    class Broker:
        def __init__(self):
            self.adjustments = []

        def record_cash_share_adjustment(self, symbol, qty, action, now):
            self.adjustments.append((symbol, qty))

    broker = Broker()
    assert reconcile_share_actions(broker, day, None, {"AAA": {"qty": 10}}, {"AAA"},
                                   {"AAA": {"isin": "NEW"}}, {(day, "AAA"): action}) == []
    assert broker.adjustments == [("AAA", expected_extra)]
