"""Run the three development-only portfolio event-guard sensitivities."""

import argparse
import datetime as dt
import json
from pathlib import Path

from india_quant.research import data, runner, target_replay
from india_quant.strategy import registry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--profile", type=int, choices=(1, 2, 3, 4), default=4)
    parser.add_argument("--monthly-streak", action="store_true")
    args = parser.parse_args()
    protocol, _ = runner.load_protocol()
    dataset = data.load(args.root, protocol, "development")
    reports = Path(__file__).resolve().parent / "reports"
    for sid in ("mom2_plain", "mom2_high52", "mom2_lowvol"):
        result = target_replay.replay(args.root, dataset, registry.get(sid),
                                      dt.date(2020, 7, 1), dt.date(2025, 10, 31),
                                      diagnostic_position_cap=2.5, public_event_guards=True,
                                      event_guard_profile=args.profile, monthly_portfolio_streak=args.monthly_streak)
        suffix = "_public_event_guards_2026-12-17.json" if args.profile == 1 else "_public_event_guards_v2_2026-12-17.json"
        if args.monthly_streak:
            suffix = "_public_event_guards_v%d_monthly_streak_2026-12-17.json" % args.profile
        if args.profile >= 3:
            suffix = "_public_event_guards_v%d%s_2026-12-17.json" % (args.profile, "_monthly_streak" if args.monthly_streak else "")
        path = reports / (sid + suffix)
        path.write_text(json.dumps(result, indent=2, default=str) + "\n", encoding="utf-8")
        print(sid, result["covered_through"], result["stopped"], result["account"]["total_return_pct"], flush=True)


if __name__ == "__main__":
    main()
