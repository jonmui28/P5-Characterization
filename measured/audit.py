"""Public replay integrity checks. Run with python measured/audit.py."""
import csv
import gzip
import json
import math
from collections import Counter
from statistics import mean
from lock import P,L,read,sha,check


def verify():
    lock=read(L/'lock.json')
    receipt=read(L/'receipt.json')
    check(receipt['seal']==sha(L/'lock.json'),'lock')
    for path,checksum in {**lock['baseline'],**lock['protocol']}.items():
        check(sha(P/path)==checksum,path)
    for name,h in receipt['outputs'].items():
        check(sha(L/name)==h,name)
    result=read(L/'effects.json')
    check(len(lock['held'])==2 and lock['attempts']==lock['held_unused']==10240,'scope')
    with gzip.open(L/'purchases.json.gz','rt')as fp:
        traces=[json.loads(line)for line in fp]
    with (L/'trajectories.csv').open(newline='')as fp:
        scores=list(csv.DictReader(fp))
    table={(int(q['slot']),q['arm']):q for q in scores}
    check(len(table)==len(scores)==len(traces)==320,'size')
    matched={}
    by_policy=Counter()
    for event in traces:
        arm=event['arm']
        key=event['library']
        slot=event['slot']
        record=table.pop((slot,arm))
        history=event['history']
        check(int(record['attempts'])==len(history)==32 and key==record['library'],'count')
        check(slot==10000+100*event['index']+event['start'],'slot')
        check(sum(not step['valid']for step in history)==int(record['failed']),'missing labels')
        selected=[s['site']for s in history]
        check(len(set(selected))==32,'repeat')
        check(matched.setdefault(slot,selected[:8])==selected[:8],'start')
        visible=[]
        for t,step in enumerate(history,1):
            check(step['visible']==sorted(visible)and step['price']==t,'paid-only release')
            release=sorted(selected[:8] if t==8 else selected[t-2:t]) if arm!='C' and t>=8 and t%2==0 else []
            check(step['release']==release,'batch')
            visible.extend(release)
        check(len(visible)==int(record['profiles']),'profiles')
        by_policy[key,arm]+=1
    check(len(matched)==40 and not table and len(by_policy)==16 and set(by_policy.values())=={20},'balance')
    for key,x in result['comparisons'].items():
        check(len(x['comparisons'])==28,'all contrasts')
        def arm_scores(arm):
            values=[r for r in scores if r['library']==key and r['arm']==arm]
            return [float(z['best']) for z in sorted(values,key=lambda r:int(r['start']))]
        for label,info in x['comparisons'].items():
            policy,control=label.split('-')
            paired=[a-b for a,b in zip(arm_scores(policy),arm_scores(control),strict=True)]
            check(len(paired)==20 and paired==info['slots'],'paired differences')
            check(math.isclose(mean(paired),info['mean'],abs_tol=1e-12),'mean')
            check([sum(z>0 for z in paired),paired.count(0),sum(z<0 for z in paired)]==
                  [info['wins'],info['ties'],info['losses']],'paired signs')
    receipts=read(L/'tracking.json')
    check(len({i['run']for i in receipts if i['verified']})==2,'tracking')
    print('40 paired starts, 320 paths, 10240 selections, 56 effects and two verified tracking receipts.')


if __name__=='__main__':
    verify()
