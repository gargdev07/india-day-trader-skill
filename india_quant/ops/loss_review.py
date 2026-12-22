"""Read-only loss and recovery history for recorded development NAV paths."""
import datetime as dt
import math


def review(path):
    days = [dt.date.fromisoformat(p['date']) for p in path]
    values = [float(p['nav']) for p in path]
    if not days or days != sorted(set(days)) or any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError('Invalid daily NAV history')
    if days[-1] > dt.date(2025, 10, 31):
        raise ValueError('Outside development period')
    ends = [i for i,d in enumerate(days) if i == len(days)-1 or
            d.isocalendar()[:2] != days[i+1].isocalendar()[:2]]
    losses = []
    for a,b in zip(ends,ends[1:]):
        if values[b] >= values[a]:
            continue
        trough = min(range(a+1,b+1),key=values.__getitem__)
        recovery = next((i for i in range(b+1,len(days)) if values[i]>=values[a]),None)
        end = recovery if recovery is not None else len(days)-1
        low = min(range(a+1,end+1),key=values.__getitem__)
        losses.append(dict(anchor=str(days[a]),start=str(days[a+1]),end=str(days[b]),
            start_nav=round(values[a],2),end_nav=round(values[b],2),
            loss_inr=round(values[b]-values[a],2),return_pct=100*(values[b]/values[a]-1),
            week_low=str(days[trough]),low=str(days[low]),low_pct=100*(values[low]/values[a]-1),
            recovered=str(days[recovery]) if recovery is not None else None,
            sessions_after_week=end-b,
            suspended_sessions=sum(bool(p.get('suspended')) for p in path[a+1:end+1])))
    losses.sort(key=lambda r:r['return_pct'])
    return dict(first=str(days[0]),last=str(days[-1]),weeks=max(0,len(ends)-1),
                losing_weeks=len(losses),unrecovered=sum(r['recovered'] is None for r in losses),
                losses=losses)
