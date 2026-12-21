"""Daily prospective monthly paper coordinator. Never sends broker orders."""
import argparse
import datetime as dt
import json
from pathlib import Path

from .. import calendar as cal, safety
from ..data.atomic import publish_text
from ..paper.broker import State
from ..paper.ledger import Ledger
from .target_book import TARGET
from ..strategy import registry
from . import readiness, target_shadow

CANDIDATES=('mom2_plain','mom2_high52','mom2_lowvol')


def plan(evidence,day,first,quotes_ready):
    """Order observation before replacement capture. No historical captures."""
    evidence=evidence or {}
    captures=evidence.get('captures',[])
    last=max(captures,default=None)
    today=str(day)
    if evidence.get('unreconciled_sessions') or evidence.get('working_orders'):
        return [],'previous batch requires reconciliation'
    if evidence.get('valuation_integrity_issues'):
        return [],'previous closing valuation requires reconciliation'
    if evidence.get('journal_integrity_issues'):
        return [],'previous recorder journal integrity requires reconciliation'
    if last and last>today:
        return [],'ledger contains a future capture'
    if last:
        missing=target_shadow.missing_accounted_sessions(min(captures),day-dt.timedelta(days=1),
                                                         evidence.get('accounted_sessions',[]))
        if missing:
            return [],'earlier cash sessions require accounting: '+', '.join(missing)
    if last==today:
        return [],'today already captured'
    if today in evidence.get('manually_paused_sessions',[]):
        return [],'today accounted while monthly entries paused; no automatic repeat'
    if last and today not in evidence.get('observed_sessions',[]):
        # A started but unpriced session is not automatically retried.
        if today in evidence.get('unpriced_sessions',[]):
            return [],'today already processed with incomplete evidence'
        if not quotes_ready:
            return [],'today has no completed recorder evidence'
        return ['observe']+(['capture'] if first else []),None
    if first:
        return ['capture'],None
    return [],'waiting for first monthly decision' if not last else 'today already observed'


def required_symbols(root, day):
    """Read captured targets and held positions to extend recorder coverage."""
    symbols, issues = set(), []
    for sid in CANDIDATES:
        try:
            strategy = registry.get(sid)
            path = Path(root)/'live'/'target_shadow'/strategy.definition.key()/'shadow.sqlite'
            if not path.is_file(): continue
            # Withdrawal blocks new strategy intents, not passive recording of
            # existing inventory. A revoked book may still have positions to mark.
            eligible = True
            try:
                target_shadow.require_paper_candidate(strategy)
            except ValueError as exc:
                eligible = False
                issues.append(f'{sid}: {exc}; held-position recording only')
            ledger = Ledger(path, read_only=True)
            try:
                state, last = State(), None
                for event in ledger.events():
                    if event['kind'] == TARGET:
                        target = event['payload']
                        if (target['key'] != strategy.definition.key() or target['fingerprint'] != strategy.definition.fingerprint()
                            or target['date'] >= str(day)):
                            raise ValueError('invalid or non-prior capture')
                        last = target
                    state.apply(event)
                symbols.update(state.open_positions())
                if eligible and last: symbols.update(t['symbol'] for t in last['targets'])
            finally:
                ledger.close()
        except Exception as exc:
            issues.append(f'{sid}: {exc}')
    return sorted(symbols), issues


def quote_paths(h,day,now):
    """Use the main book's normalized files corresponding to closed raw journals."""
    folder=h['feed']/str(day)
    try:
        state=json.loads((folder/'status.json').read_text(encoding='utf-8'))
        written=cal.to_ist(dt.datetime.fromisoformat(state['written']))
        session=cal.session(day)
        if (not state['state'].startswith('stopped:') or state.get('runtime_failed') or state.get('connected')
            or written.date()!=day or not cal.cash_final_close(session)<=written<=now):return []
        raw=sorted(folder.glob('frames-*.jsonl'))
        norm=h['intraday']/'normalized'/str(day)
        paths=[norm/p.name for p in raw]
        if not paths or any(not p.is_file() or not p.stat().st_size for p in paths):return []
        if {p.name for p in norm.glob('frames-*.jsonl')}!={p.name for p in raw}:return []
        telemetry=json.loads((h['intraday']/'telemetry.json').read_text(encoding='utf-8'))
        observed=cal.to_ist(dt.datetime.fromisoformat(telemetry['at']))
        market_time=cal.to_ist(dt.datetime.fromisoformat(telemetry['market_time']))
        if (observed.date()!=day or not cal.cash_final_close(session)<=observed<=now
            or market_time.date()!=day or market_time<session.open+dt.timedelta(minutes=2)
            or set(telemetry['files'])!={p.name for p in raw}
            or telemetry.get('health',{}).get('status')!='ok'):return []
        if not (h['news']/'events.jsonl').is_file():return []
        return paths
    except (OSError,ValueError,KeyError,TypeError,AttributeError):return []


def run(root,homes,now,*,execute=False,invoke=None):
    """Only today's completed primary session can create an observation/capture."""
    root=Path(root); now=cal.to_ist(now);day=now.date()
    report={'day':str(day),'executed':execute,'strategies':{},'state':'waiting'}
    if safety.LIVE_TRADING_ENABLED:
        report['reason']='paper-only coordinator refuses a live-enabled build';return report
    if cal.primary_session(day) is not True:
        report['reason']='today is not a verified cash session';return report
    session=cal.session(day)
    if not session or session.close is None or now<cal.cash_final_close(session):
        report['reason']='today has not completed';return report
    try:
        manifest=json.loads((root/'processed'/'manifest.json').read_text(encoding='utf-8'))
        if (manifest.get('complete_through')!=str(day) or manifest.get('datasets',{}).get('cash')!=str(day)
            or not (root/'validated'/'cm'/(str(day)+'.parquet')).is_file()):
            report['reason']='today has no completed validated cash watermark';return report
    except (OSError,ValueError,TypeError):
        report['reason']='cannot verify current data publication';return report
    paths=quote_paths(homes,day,now)
    first=target_shadow.first_cash_session(day)==day
    report.update({'state':'checked','quote_files':[p.name for p in paths],'first_session':first})
    invoke=invoke or target_shadow.main
    source_cache={}
    for sid in CANDIDATES:
        result={};report['strategies'][sid]=result
        try:
            strategy=registry.get(sid);target_shadow.require_paper_candidate(strategy)
            ledger=root/'live'/'target_shadow'/strategy.definition.key()/'shadow.sqlite'
            roots=(homes['intraday']/'normalized',homes['feed']) if 'intraday' in homes and 'feed' in homes else None
            evidence=readiness.shadow_evidence(ledger,strategy,journal_roots=roots,source_cache=source_cache,reference_root=root)
            actions,reason=plan(evidence,day,first,bool(paths))
            result.update({'actions':actions,'reason':reason,'completed':[]})
            if not execute:continue
            for action in actions:
                args=[action,sid,'--root',str(root),'--day',str(day)]
                if action=='observe':args+=['--news',str(homes['news']),'--raw-root',str(homes['feed']),'--quotes']+[str(p) for p in paths]
                code=invoke(args)
                if code!=0:raise ValueError('target command did not succeed')
                result['completed'].append(action)
                # Require today's observed session before a replacement capture.
                if action=='observe' and 'capture' in actions:
                    updated=readiness.shadow_evidence(ledger,strategy,journal_roots=roots,source_cache=source_cache,reference_root=root)
                    if str(day) not in (updated or {}).get('observed_sessions',[]):
                        raise ValueError('today was not a qualifying observation; replacement capture withheld')
        except (Exception,SystemExit) as exc:
            result['error']=f'{type(exc).__name__}: {exc}'
    return report


def main(argv=None):
    from ..ops import homes
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--execute',action='store_true')
    a=p.parse_args(argv);r=run(a.root,homes(),dt.datetime.now(cal.ist()),execute=a.execute)
    if a.execute:
        publish_text(a.root/'live'/'target_shadow'/'daily_status.json',json.dumps(r,indent=2))
    print(json.dumps(r,indent=2))
    return int(any('error' in s for s in r['strategies'].values()))


if __name__=='__main__':raise SystemExit(main())
