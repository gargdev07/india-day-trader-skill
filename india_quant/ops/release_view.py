"""Read-only current release and version-specific research evidence for the terminal."""
import datetime as dt
import hashlib
import math
from collections import Counter
import json
from pathlib import Path

from .. import calendar as cal, safety
from ..live import readiness
from ..live.target_daily import CANDIDATES
from ..research import experiments, runner
from ..strategy import registry, sim
from . import REPO, homes

STAGES = {'development': ('development', 'revision_development', 'reference'),
          'validation': ('validation', 'revision_validation'), 'holdout': ('holdout',)}


def evidence_rows(records, protocol_sha, *, chain_ok):
    """Latest record per stage, exact version only, explicitly indicate stale evidence."""
    rows = []
    for key in sorted(registry.keys()):
        definition = registry.REGISTRY[key]().definition
        own = [r for r in records if r.get('strategy') == key]
        row = {'key': key, 'name': definition.name, 'kind': definition.kind,
               'status': registry.status_for(definition) or 'UNREVIEWED_VERSION', 'stages': {}}
        for stage, kinds in STAGES.items():
            record = next((r for r in reversed(own) if r.get('kind') in kinds), None)
            if record is None:
                row['stages'][stage] = None
                continue
            current = (chain_ok and record.get('fingerprint') == definition.fingerprint()
                       and record.get('engine_version') == sim.ENGINE_VERSION
                       and record.get('protocol_sha256') == protocol_sha)
            m = record.get('metrics') or {}
            if stage in ('validation', 'holdout'): m = m.get('base') or m
            row['stages'][stage] = {'id':record.get('id'), 'at':record.get('at'), 'verdict':record.get('verdict'),
                'current_engine_definition_protocol':current, 'trades':m.get('trades'), 'avg_r_net':m.get('avg_r_net'),
                'profit_factor':m.get('profit_factor'), 'net_inr':m.get('net_inr'),
                'failed_checks':[c.get('name') for c in (record.get('checks') or []) if c.get('pass') is False]}
        rows.append(row)
    return rows


def strategy_evidence(key):
    """Exact-version experiment history, including historical and failed runs.
    No holdout opening, experiment mutation, or strategy execution here.
    """
    if key not in registry.REGISTRY:
        return {'registered': False, 'chain_ok': None, 'runs': [], 'stages': {}}
    records = experiments.read()
    errors = experiments.verify()
    _, sha = runner.load_protocol()
    row = next(x for x in evidence_rows(records, sha, chain_ok=not errors) if x['key'] == key)
    definition = registry.REGISTRY[key]().definition
    runs = []
    for r in reversed(records):
        if r.get('strategy') != key:
            continue
        metrics = r.get('metrics') or {}
        if not isinstance(metrics, dict):
            metrics = {}
        base = metrics.get('base') or metrics
        if not isinstance(base, dict):
            base = {}
        fields = ('trades', 'win_rate', 'avg_r_net', 'profit_factor', 'max_drawdown_r',
                  'net_inr', 'costs_inr', 'avg_hold_days', 'sum_r_net', 'by_year')
        runs.append({'id':r.get('id'), 'kind':r.get('kind'), 'at':r.get('at'),
                     'period':r.get('period'), 'verdict':r.get('verdict'),
                     'current':not errors and r.get('fingerprint')==definition.fingerprint()
                         and r.get('engine_version')==sim.ENGINE_VERSION and r.get('protocol_sha256')==sha,
                     'metrics':{k:base.get(k) for k in fields if k in base},
                     'checks':[{'name':c.get('name'), 'pass':c.get('pass'), 'rule':c.get('rule'),
                                'value':c.get('value')} for c in (r.get('checks') or []) if isinstance(c,dict)],
                     'variants':r.get('variants')})
    return {'registered':True,'chain_ok':not errors,'stages':row['stages'],'runs':runs}


def _read(path):
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return None


def intraday_candidate_reports(root):
    """Read-only research shelf; never feeds the registry, order gates or paper counts."""
    root=Path(root)
    retest_names=['intraday_cost_aware_retest_'+s+'_2026-12-21.json' for s in ('yahoo','breadth','remaining')]
    redesign_names=[f'intraday_redesign_cache_{i}_2026-12-21.json' for i in range(6)]
    specs=[('cost_aware_retest','Opening-range retest','ORB family',retest_names,
            '30-minute range; first bullish retest after a breakout by 11:00; midpoint stop; 2R target; 20% cost-to-risk budget.'),
           ('vwap_trend_pullback','VWAP trend pullback','VWAP family',redesign_names,
            'Rising VWAP, three closes above VWAP, one below and a bullish reclaim from 10:00–12:00; pullback low stop, 2R target; 20% cost budget.'),
           ('failed_breakdown','Opening-range failed breakdown','Mean reversion family',redesign_names,
            '30-minute range; close below range then bullish reclaim before noon; stop below sweep low; midpoint target at least 1.5R; 20% cost budget.')]
    rows=[]
    for key,name,family,files,rule in specs:
        reports=[_read(root/f) for f in files]; reports=[r for r in reports if r and r.get('scenarios')]
        scenarios={}
        for label in ('base','stress'):
            groups=[r['scenarios'].get(label,{}).get(key) for r in reports]; groups=[g for g in groups if g is not None]
            if not groups:continue
            n=sum(g.get('trades',0) for g in groups); unresolved=sum(g.get('unresolved',0) for g in groups)
            def weighted(metric):
                available=[g for g in groups if g.get('trades',0)>0 and g.get(metric) is not None]
                count=sum(g['trades'] for g in available)
                return sum(g['trades']*g[metric] for g in available)/count if count else None
            scenarios[label]={'trades':n,'unresolved':unresolved,'gross_r':weighted('avg_gross_r'),
                              'net_r':weighted('avg_net_r'),'fee_r':weighted('avg_fee_r'),
                              'negative_groups':sum(g.get('avg_net_r') is not None and g['avg_net_r']<0 for g in groups)}
        status='NOT TESTED' if not reports else 'PARTIAL EVIDENCE' if len(reports)<len(files) else 'EXPLORATORY ONLY'
        if status=='EXPLORATORY ONLY':
            values=[s.get('net_r') for s in scenarios.values()]
            if any(v is not None and v<=0 for v in values):status='NEGATIVE EXPLORATORY'
            elif values and all(v is not None and v>0 for v in values):status='POSITIVE EXPLORATORY'
        rows.append({'id':key,'name':name,'family':family,'rule':rule,'status':status,'approved':False,
                     'reports_complete':len(reports)==len(files),'report_count':len(reports),'expected_reports':len(files),
                     'sources':[f for f in files if (root/f).is_file()], 'scenarios':scenarios,
                     'period':'2026-08-18 to 2026-11-13; 60 cache sessions; no formal holdout',
                     'blockers':['Independent historical and forward evidence not established',
                                 'No portfolio execution or order authorization']+
                                 (['Insufficient resolved trade count'] if scenarios.get('base',{}).get('trades',0)<100 else [])+
                                 (['Unresolved trades'] if scenarios.get('base',{}).get('unresolved',0) else [])+
                                 (['Negative stressed subgroup'] if scenarios.get('stress',{}).get('negative_groups',0) else [])})
        if key=='cost_aware_retest':
            names=['intraday_retest_chronology_pilot_2026-12-21.json']+[f'intraday_retest_chronology_batch_{i}_2026-12-21.json' for i in range(1,4)]
            pilots=[_read(root/f) for f in names]; pilots=[p for p in pilots if p and p.get('scenarios')]
            if pilots:
                chronology={'evidence':f'{len(pilots)}/4 earlier-date Kotak batches; 2025-01-01 to 2025-06-30. Not a formal holdout.',
                            'coverage':{s:v for p in pilots for s,v in p.get('coverage',{}).items()},'scenarios':{}}
                for label in ('base','stress'):
                    groups=[p['scenarios'].get(label,{}).get(key,{}) for p in pilots]
                    n=sum(g.get('trades',0) for g in groups)
                    chronology['scenarios'][label]={key:{'trades':n,'unresolved':sum(g.get('unresolved',0) for g in groups),
                        'avg_net_r':sum(g['trades']*g['avg_net_r'] for g in groups if g.get('trades',0) and g.get('avg_net_r') is not None)/n if n else None}}
                rows[-1]['chronology']=chronology
                rows[-1]['blockers'].append('Earlier-date sample has too few qualifying trades')
                rows[-1]['sources'] += [f for f in names if (root/f).is_file()]
    # A blocked full run is not zero trades or failed profitability. Only completed evidence may replace it.
    relative=(_read(root/'intraday_relative_strength_2026-12-21.json') or
              _read(root/'intraday_relative_strength_offline_2026-12-21.json'))
    bounded=_read(root/'intraday_relative_strength_bounded_2026-12-21.json')
    result=relative or bounded
    partial=bool(bounded and not relative)
    rows.append({'id':'intraday_relative_strength','name':'Afternoon relative strength','family':'Momentum family',
                     'rule':'At 09:45 require positive stock return exceeding Nifty return; enter 14:40, exit by 15:10.',
                     'status':'PARTIAL EVIDENCE' if partial else 'EXPLORATORY ONLY' if relative else 'RESULT NOT AVAILABLE',
                     'approved':False,'scenarios':{s:{'trades':v.get('candidate',{}).get('trades'),'unresolved':v.get('candidate',{}).get('unresolved'),
                         'net_inr':v.get('candidate',{}).get('net'),'control_net_inr':v.get('unconditional',{}).get('net')}
                         for s,v in (result or {}).get('scenarios',{}).items()},
                     'sources':([f for f in ('intraday_relative_strength_2026-12-21.json','intraday_relative_strength_offline_2026-12-21.json','intraday_relative_strength_bounded_2026-12-21.json') if (root/f).is_file()]),
                     'period':'2025-01-01 to 2025-06-30; partial diagnostic' if partial else '2021-11-22 to 2025-10-31 planned',
                     'blockers':(['Full historical runner interrupted; no complete preregistered result'] if not relative else [])+['No independent qualification']})
    # Frozen prospective assessment is separate from all exploratory and historical diagnostics.
    from . import qualification as audit
    reports=sorted(root.glob('intraday_qualification_execution_window_prospective_*.json'))
    qualification=None
    invalid=False
    if reports:
        try:
            latest=reports[-1]
            day=dt.date.fromisoformat(latest.stem.rsplit('_',1)[-1])
            if day>dt.datetime.now(cal.ist()).date():
                raise ValueError('Future evidence')
            lock_bytes=(root.parent.parent/audit.LOCK).read_bytes()
            doc=_read(latest)
            audit.validate_evidence(doc,day,lock_bytes)
            qualification=doc
        except (OSError,ValueError,TypeError,AttributeError,KeyError,OverflowError):
            invalid=True
    diagnostic=(_read(root/'intraday_qualification_execution_window_diagnostic_2026-12-21.json') or
                _read(root/'intraday_qualification_diagnostic_2026-12-21.json') or {})
    for row in rows:
        key=row['id']; q=(qualification or {}).get('candidates',{}).get(key)
        if q:
            row['qualification']={'status':q.get('status'),'historical_pass':q.get('historical_pass',False),'approved':False,
                'scenarios':{k:q.get(k) for k in ('base','stress')},'expected_sessions':qualification.get('expected_sessions',0),
                'coverage':qualification.get('coverage',{}),'start':qualification.get('start'),'end':qualification.get('end'),
                'paper_verified':False,'review_verified':False,'diagnostic_coverage':diagnostic.get('coverage',{}),
                'diagnostic_result':diagnostic.get('candidates',{}).get(key),
                'execution_slots':qualification.get('execution_slots',75),'window':'2026-12-22 to 2027-06-30'}
        elif key=='intraday_relative_strength':
            row['qualification']={'status':'NOT ELIGIBLE: NEGATIVE DEVELOPMENT RESULT','approved':False}
        elif invalid:
            row['qualification']={'status':'INVALID PROSPECTIVE REPORT','approved':False,'historical_pass':False}
    return rows


def development_reports(repo=REPO):
    """Dated, explicitly historical diagnostics; never imply approval."""
    root = Path(repo)/'research'/'reports'
    rob = _read(root/'portfolio_robustness_2026-12-20.json') or {}
    from .loss_review import review
    rows = []
    for sid, filename in [('mom2_plain','exposure_benchmark_plain_high52_2026-12-20.json'),
                          ('mom2_high52','exposure_benchmark_plain_high52_2026-12-20.json'),
                          ('mom2_lowvol','exposure_benchmark_lowvol_2026-12-20.json')]:
        result = (_read(root/filename) or {}).get(sid) or {}
        account = result.get('account') or {}
        if not account: continue
        try:
            loss_history=review(result['path'])
        except (KeyError,ValueError,TypeError,OverflowError):
            loss_history=None
        r = (rob.get('candidates', {}).get(sid) or {}).get('base') or {}
        rows.append({'strategy':sid, 'loss_history':loss_history, 'return_pct':account.get('total_return_pct'), 'sharpe':account.get('sharpe'),
                     'drawdown_pct':account.get('max_drawdown_pct'), 'relative_pct':r.get('relative_total_pct'),
                     'winning_months':r.get('outperforming_months'), 'months':r.get('months'), 'source':filename})
    ref = (_read(root/'etf_risk_balance_2026-12-19.json') or {}).get('scenarios', {}).get('base', {}).get('full', {}).get('equity', {}).get('metrics', {})
    intraday = _read(root/'intraday_revision_B3.json') or {}
    ir = []
    for sid, result in (intraday.get('results') or {}).items():
        a = result.get('after') or {}
        ir.append({'strategy':sid, **{k:a.get(k) for k in ('trades','sessions','avg_gross_r','avg_net_r','net_r_90pct_range','verdict')}})
    affordable=_read(root/'momentum_affordable_robustness_2026-12-21.json') or {}
    candidate=affordable.get('candidate',{}).get('account') or {}
    base=(affordable.get('paired_robustness') or {}).get('base') or {}
    stress=(affordable.get('paired_robustness') or {}).get('stress') or {}
    experiment=({'strategy':'mom2_lowvol@research-affordable-1','account':candidate,
                 'baseline':affordable.get('baseline'),'comparator':affordable.get('comparator'),
                 'screen':affordable.get('screen'),'passed':affordable.get('exploratory_pass'),
                 'relative_base':base.get('relative_total_pct'),'relative_stress':stress.get('relative_total_pct'),
                 'winning_months':base.get('outperforming_months'),'months':base.get('months'),'monthly_returns':base.get('monthly') or [],
                 'six_month_positive_fraction':next((x.get('resamples_positive_fraction') for x in base.get('block_resampling',[]) if x.get('block_months')==6),None),
                 'source':'momentum_affordable_robustness_2026-12-21.json'} if candidate else None)
    relative=_read(root/'intraday_relative_strength_2026-12-21.json') or _read(root/'intraday_relative_strength_offline_2026-12-21.json') or {}
    relative_rows=[]
    for scenario, result in relative.get('scenarios', {}).items():
        a=result.get('candidate') or {}
        relative_rows.append({'scenario':scenario, 'trades':a.get('trades'), 'net':a.get('net'), 'gross':a.get('gross'), 'fees':a.get('fees'), 'unresolved':a.get('unresolved'), 'baseline_net':(result.get('unconditional') or {}).get('net'), 'prior_rule_net':(result.get('index_direction') or {}).get('net'), 'pass':result.get('pass')})
    # Only populate this table after checking the replay against current records.
    pbo_rows=[]
    return {'pbo_portfolio':pbo_rows,'relative_strength_intraday':relative_rows,'intraday_candidates':intraday_candidate_reports(root),'portfolio':rows,'benchmark_return_pct':ref.get('total_return_pct'), 'intraday':ir,'affordable_revision':experiment,
            'portfolio_period':'2020-07 to 2025-10', 'portfolio_source':'portfolio_robustness_2026-12-20.json',
            'intraday_source':'intraday_revision_B3.json (2026-11-18)', 'evidence':'Development diagnostics only; no independent approval.'}


def strategy_diagnostics(key, repo=REPO):
    """Known dated diagnostics, mapped only to the tested strategy versions."""
    root=Path(repo)/'research'/'reports'
    monthly={'mom2_plain@1','mom2_high52@1','mom2_lowvol@1'}
    intraday={'intraday_orb@runtime','intraday_orb_volume@runtime','intraday_vwap_reclaim@runtime',
              'orb_15m@1','vwap_reclaim@1','intraday_mean_reversion@1','gap_and_go@1'}
    sid=key.split('@')[0]
    if key in monthly:
        reports=development_reports(repo)
        row=next((x for x in reports['portfolio'] if x['strategy']==sid),None)
        return {'kind':'monthly','result':row,'benchmark_return_pct':reports['benchmark_return_pct'],
                'period':reports['portfolio_period'],'source':reports['portfolio_source'],
                'related_revision':reports.get('affordable_revision') if sid=='mom2_lowvol' else None} if row else None
    if key in intraday:
        report=_read(root/'intraday_revision_B3.json') or {}
        result=(report.get('results') or {}).get(sid)
        if result:
            return {'kind':'intraday','source':'intraday_revision_B3.json','result':result,
                    'confirmatory':(_read(Path(repo)/'research'/'gap_and_go_confirmatory.json') if key=='gap_and_go@1' else None)}
    return None


def failure_summary(rows):
    """Count latest current-engine failures, never count trials as strategies."""
    out={}
    for stage in STAGES:
        verdicts=Counter(); failures=Counter()
        for row in rows:
            rec=row['stages'].get(stage)
            if not rec:
                verdicts['NOT_RUN']+=1
            elif not rec.get('current_engine_definition_protocol'):
                verdicts['HISTORICAL']+=1
            else:
                verdicts[rec.get('verdict') or 'UNKNOWN']+=1
                if rec.get('verdict')=='FAIL':
                    failures.update(set(rec.get('failed_checks') or []))
        out[stage]={'counts':dict(verdicts),'failed_checks':[{'check':k,'versions':v} for k,v in failures.most_common()]}
    return out


def research_triage(rows):
    """Separate economic failure, weak positive evidence and obsolete statistical gate cases.

    This is a diagnostic only, never an alternate approval protocol.
    """
    result = {'nonpositive_development': [], 'positive_development_but_failed': [],
              'pbo_only_validation': [], 'other_validation_failures': [], 'unreviewed_versions': []}
    for row in rows:
        key = row['key']
        if row['status'] == 'UNREVIEWED_VERSION':
            result['unreviewed_versions'].append(key)
        dev = row['stages'].get('development') or {}
        if dev.get('current_engine_definition_protocol') and dev.get('verdict') == 'FAIL':
            avg = dev.get('avg_r_net')
            if avg is not None:
                name = 'nonpositive_development' if avg <= 0 else 'positive_development_but_failed'
                result[name].append({'key': key, 'avg_r_net': avg, 'profit_factor': dev.get('profit_factor'), 'failed_checks':dev.get('failed_checks', [])})
        val = row['stages'].get('validation') or {}
        if val.get('current_engine_definition_protocol') and val.get('verdict') == 'FAIL':
            checks = val.get('failed_checks') or []
            result['pbo_only_validation' if set(checks) == {'PBO (CSCV)'} else 'other_validation_failures'].append({'key':key, 'failed_checks':checks})
    return result


def gate_work(check):
    """Group unresolved work without weakening a release requirement."""
    if check in {'live_lock','broker_route','overnight_protection'}:
        return 'Engineering / release lock'
    if check in {'funds_reconciliation','holdings_reconciliation'}:
        return 'Broker account verification'
    if check in {'research_holdout','portfolio_edge','strategy_review'}:
        return 'Independent research evidence'
    if check in {'cash_data','adjusted_cash_data','next_month_calendar'}:
        return 'Data / calendar'
    if check.startswith('shadow_') or check in {'closing_valuation','sector_provenance','quote_provenance'}:
        return 'Prospective paper evidence'
    return 'Operator / other'

def replay_rows(ops, data, context):
    corrected = ops/'pbo_replay_exit_series_20261222.json'
    path = corrected if corrected.exists() else ops/'pbo_replay_20261222.json'
    raw = path.read_bytes()
    report = json.loads(raw)
    candidates = report['candidates']
    if (len(candidates) != 5 or set(candidates) != set(context['candidates'])
            or report['window'] != context['window'] or report['capital'] != 100000):
        raise ValueError('Wrong replay scope')
    audit = _read(ops/'pbo_exit_coverage.json')
    matches = {}
    if (path != corrected and isinstance(audit, dict)
            and audit.get('replay_sha256') == hashlib.sha256(raw).hexdigest()
            and isinstance(audit.get('matched'), dict)):
        source = data/'processed/cash_exit_series_adjusted.parquet'
        try:
            if audit.get('source_sha256') == hashlib.sha256(source.read_bytes()).hexdigest():
                matches = audit['matched']
        except OSError:
            pass
    result = []
    for key, row in candidates.items():
        if any(not row[field] or row[field] != context['candidates'][key][field]
               for field in ('record','trades_sha256')):
            raise ValueError('Replay provenance mismatch')
        if row.get('withheld'):
            count = len({(item['symbol'],item['date']) for item in row['missing']})
            if not count:
                raise ValueError('Unexplained withheld result')
            found = matches.get(key)
            result.append(dict(strategy=key, withheld=True, required=count,
                               located=found if type(found) is int and 0 <= found <= count else None))
            continue
        a, b = row['account'], row['control']
        if (any(type(row[k]) is not int or row[k] < 0 for k in ('offered','closed','open','refused','trades'))
                or row['offered'] != row['trades'] or row['open'] != 0
                or row['closed'] + row['refused'] != row['offered']
                or a['start'] != b['start'] or a['end'] != b['end'] or a['end'] != report['window'][1]
                or b['final'] != row['control_audit']['final']
                or any(not math.isfinite(row[k]) or row[k] < 0 for k in ('costs','control_costs'))
                or not math.isclose(a['total_return_pct'] - b['total_return_pct'],
                                    row['excess_return_pct'], abs_tol=1e-7)):
            raise ValueError('Replay totals disagree')
        for metrics in (a,b):
            if (not math.isfinite(metrics['cagr_pct']) or not 0 <= metrics['max_drawdown_pct'] <= 100
                    or not math.isclose(metrics['final']/1000 - 100, metrics['total_return_pct'], abs_tol=.00501)):
                raise ValueError('Invalid account metrics')
        result.append(dict(row,strategy=key))
    return result


def replay_validation(portfolio, rows, records):
    """Separate validation on the same strategy version and development data."""
    by_id = {r['id']:r for r in records}
    stages = {r['key']:r['stages'].get('validation') for r in rows}
    for account in portfolio:
        key = account['strategy']
        stage = stages.get(key) or {}
        account['validation'] = 'Unverified'
        account.pop('validation_pbo', None)
        account.pop('pbo_rule', None)
        account.pop('grid_positive', None)
        account.pop('grid_total', None)
        if not stage.get('current_engine_definition_protocol'):
            continue
        validation = by_id.get(stage['id'])
        development = by_id.get(account.get('record'))
        if (not validation or not development or not development.get('data')
                or validation.get('data') != development['data']
                or validation.get('strategy') != key or development.get('strategy') != key
                or validation['id'] <= development['id']):
            continue
        account['validation'] = validation.get('verdict') or 'Unverified'
        grid = (validation.get('metrics') or {}).get('sensitivity')
        if (isinstance(grid,dict) and grid and len(grid)==validation.get('variants')
                and all(type(v) in (float,int) and math.isfinite(v) for v in grid.values())):
            account['grid_total'] = len(grid)
            account['grid_positive'] = sum(v>0 for v in grid.values())
        for check in validation.get('checks') or []:
            if check.get('name') == 'PBO (CSCV)' and type(check.get('value')) in (int,float) and 0 <= check['value'] <= 1:
                account['validation_pbo'] = check['value']
                account['pbo_rule'] = check.get('rule')


def build(h=None, now=None):
    h = h or homes(); now = now or dt.datetime.now(cal.ist())
    _, sha = runner.load_protocol()
    records = experiments.read(); errors = experiments.verify()
    rows = evidence_rows(records, sha, chain_ok=not errors)
    reports = []
    for sid in CANDIDATES:
        try:
            reports.append(readiness.assess(h['data'], registry.get(sid), now, runtime_homes=h))
        except Exception as exc:
            reports.append({'strategy':registry.get(sid).definition.key(), 'ready':False,
                            'checks':{'audit_error':{'passed':False,'detail':f'{type(exc).__name__}: {exc}'}}})
    diagnostics=development_reports()
    ops_home=h.get('ops')
    from .collection_job import inspect_jobs
    if h.get('history') and h.get('data'):
        diagnostics['collection_jobs'] = inspect_jobs(h, now)
    if ops_home:
        from ..research import short_etf
        from .alerts import last_nightly_session
        etf_report=_read(ops_home/short_etf.REPORT)
        if etf_report is not None:
            try:
                diagnostics['short_etf']=short_etf.dashboard(etf_report,last_nightly_session(h['data']))
            except (KeyError,TypeError,ValueError,AttributeError,OSError,OverflowError):
                diagnostics['short_etf']={'error':'Short ETF report unavailable or inconsistent.'}
    pbo_context=_read(ops_home/'pbo_context.json') if ops_home else None
    if isinstance(pbo_context,dict) and isinstance(pbo_context.get('development_attribution'),dict):
        context=pbo_context['development_attribution']
        current={r['key']:r.get('stages',{}).get('development') for r in rows}
        context['stale']=bool(errors) or any(not current.get(k) or not current[k].get('current_engine_definition_protocol') or current[k].get('id')!=v.get('record') for k,v in context.get('candidates',{}).items())
        diagnostics['pbo_context']=context
        if context['stale']:
            diagnostics['replay_issue']='Development records changed. Replay hidden.'
        else:
            try:
                portfolio=replay_rows(ops_home,h['data'],context)
                replay_validation(portfolio,rows,records)
                diagnostics['pbo_portfolio']=portfolio
                history=_read(ops_home/'momentum_history.json')
                if isinstance(history,dict) and history.get('protocol_sha256')==sha and history.get('window')==context['window']:
                    from ..research.momentum_comparison import KEYS
                    refs={x['strategy']:x.get('record') for x in portfolio if x['strategy'] in KEYS}
                    if (len(refs)==len(KEYS) and refs==history.get('records')
                            and isinstance(history.get('strategies'),dict)
                            and set(history['strategies'])==set(KEYS)
                            and all(isinstance(v,dict) and isinstance(v.get('mismatch_dates'),list)
                                    and isinstance(v.get('skipped'),list) for v in history['strategies'].values())):
                        diagnostics['momentum_history']=history
            except FileNotFoundError:
                diagnostics['replay_issue']='No saved development replay.'
            except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError):
                diagnostics['replay_issue']='Replay unreadable or inconsistent with current evidence. Results hidden.'
    if diagnostics.get('pbo_portfolio') and not errors:
        from ..research import momentum_comparison
        try:
            diagnostics['momentum_comparison'] = momentum_comparison.build(
                h['data'],records,diagnostics['pbo_portfolio'],context['window'])
        except (OSError,KeyError,ValueError,TypeError,StopIteration,EOFError,OverflowError):
            diagnostics['momentum_comparison'] = None
    market_audit = _read(ops_home / 'market_context.json') if ops_home else None
    if isinstance(market_audit, dict):
        market_audit['stale'] = market_audit.get('protocol_sha256') != sha or market_audit.get('experiment_count') != len(records) or bool(errors)
        from ..research.market_context import validation_diagnosis
        if not market_audit['stale']:
            market_audit['validation'] = validation_diagnosis(records,rows)
        market_audit['limitations'] = [line for line in market_audit.get('limitations',[])
                                       if not line.startswith('Base fold is signal year;')]
        diagnostics['market_context'] = market_audit
    try:
        if ops_home is None:raise ValueError('monitor home not supplied')
        collection = json.loads((ops_home / 'qualification_status.json').read_text(encoding='utf-8'))
        if not isinstance(collection, dict):
            raise ValueError('invalid qualification status')
        collection['monitor_stale'] = collection.get('as_of') != now.date().isoformat()
        diagnostics['qualification_collection'] = collection
    except (OSError, ValueError):
        diagnostics['qualification_collection'] = {'state': 'MONITOR NOT RUN'}
    confirm=next((r for r in reversed(records) if r.get('kind')=='confirmatory' and str(r.get('strategy','')).split('@')[0]=='gap_and_go'),None)
    diagnostics['gap_and_go_confirmatory']={k:confirm.get(k) for k in ('id','verdict','at','strategy')} if confirm and not errors else None
    from ..live import target_control
    from ..research import prospective_shadow
    prospective=None
    if prospective_shadow.PLAN.exists():
        try:
            from . import pbo_observation
            prospective=pbo_observation.inspect(h,now)
        except (KeyError,ValueError,OSError,RuntimeError,__import__('sqlite3').Error) as exc:
            prospective={'error':str(exc),'promotion_allowed':False}
    return {'as_of':now.isoformat(), 'monthly_entry_control':target_control.status(h['data']), 'live_enabled':safety.LIVE_TRADING_ENABLED,
            'monthly':reports, 'research':rows, 'chain_ok':not errors, 'experiment_count':len(records),
            'status_counts':dict(Counter(r['status'] for r in rows)), 'engine_version':sim.ENGINE_VERSION,
            'prospective_pbo':prospective,'diagnostics':diagnostics,'failure_summary':failure_summary(rows), 'research_triage':research_triage(rows),
            'gate_work':{k:gate_work(k) for r in reports for k in r['checks']}}
