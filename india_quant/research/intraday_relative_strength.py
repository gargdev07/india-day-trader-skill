"""Fixed relative-strength filter on the existing costed afternoon simulation."""
import argparse
import json
from pathlib import Path
from . import afternoon_direction as A


def signal(stock, index):
    if not stock or not index or len(stock)<6 or len(index)<6:
        return None
    if not all(A.valid_bar(x) for x in stock[:6]+index[:6]):
        return None
    sr = stock[5]['c']/stock[0]['o']-1
    ir = index[5]['c']/index[0]['o']-1
    return sr>0 and sr>ir


def evaluate(history, root):
    market, ref, quarantine, data, index=A.load(history,root)
    prior, coverage=A.get_samples(market,ref,quarantine,data,index)
    candidate=[]; unknown=0
    for day,symbol,_,bars in prior:
        condition=signal(data[symbol].get(day),index.get(day))
        if condition is None:
            unknown+=1
            continue
        candidate.append((day,symbol,condition,bars))
    scenarios={}
    for label,bps,mult in [('base',3,1),('stress',10,2)]:
        a=A.score(candidate,bps,mult,True); b=A.score(prior,bps,mult,False); c=A.score(prior,bps,mult,True)
        checks={'positive_net':a['net']>0,'better_than_both_controls':a['net']>max(b['net'],c['net']),
                'positive_years':sum(x>0 for x in a['year_net'].values())>=3,'minimum_trades':a['trades']>=100,
                'resolved':unknown==a['unresolved']==0}
        scenarios[label]={'candidate':a,'unconditional':b,'index_direction':c,'checks':checks,'pass':all(checks.values())}
    return {'evidence':'exploratory_development_only','window':[str(A.START),str(A.END)],'coverage':{**coverage,'unknown_morning_signals':unknown},
            'scenarios':scenarios,'exploratory_pass':all(x['pass'] for x in scenarios.values())}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('history','root','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():parser.error('output already exists')
    result=evaluate(args.history,args.root)
    with args.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print('coverage',result['coverage'])
    for name,row in result['scenarios'].items():
        print(name,{k:{m:v[m] for m in ('trades','net','gross','fees','unresolved','year_net')} for k,v in row.items() if k in ('candidate','unconditional','index_direction')},row['checks'])
    print('exploratory_pass',result['exploratory_pass'])


if __name__=='__main__':main()
