import pytest
import datetime as dt

from india_quant.live import target_shadow
from india_quant.strategy import registry


def test_only_approved_monthly_candidates_can_run():
    assert target_shadow.require_paper_candidate(registry.get("mom2_plain")) == "PAPER_ACTIVE"
    with pytest.raises(ValueError, match="not approved"):
        target_shadow.require_paper_candidate(registry.get("mom2_residual"))
    with pytest.raises(ValueError, match="hold-while-selected"):
        target_shadow.require_paper_candidate(registry.get("trend_pullback"))


def test_rejected_candidate_cannot_create_a_ledger(tmp_path):
    with pytest.raises(SystemExit) as exc:
        target_shadow.main(["capture", "mom2_residual", "--root", str(tmp_path)])
    assert exc.value.code == 2
    assert not list(tmp_path.iterdir())


def test_missing_or_stale_approval_fails_closed(monkeypatch):
    monkeypatch.setattr(registry, "status_for", lambda definition: None)
    with pytest.raises(ValueError, match="not approved"):
        target_shadow.require_paper_candidate(registry.get("mom2_plain"))


def test_missing_accounted_sessions_distinguishes_weekend_and_unverified_calendar():
    missing = target_shadow.missing_accounted_sessions
    assert missing('2026-12-03', dt.date(2026,12,6), []) == ['2026-12-04']
    assert missing('2026-12-03', dt.date(2026,12,6), ['2026-12-04']) == []
    assert missing('2026-11-05', dt.date(2026,11,8), []) == ['2026-11-06', '2026-11-08']
    with pytest.raises(ValueError, match='unverified cash calendar'):
        missing('2027-01-01', dt.date(2027,1,2), [])
