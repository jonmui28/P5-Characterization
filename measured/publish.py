"""Publish aggregate measurements for each completed real frame to hosted MLflow."""
import sys
from pathlib import Path
from lock import P,L,read,pin,check,sha


def metrics(item):
    summary=read(L/'effects.json')
    arm_data=summary['comparisons'][item['key']]
    row=dict(attempts=5120,starts=20,policies=8,initial=8,adaptive=24,budget=32,profiles=4480)
    row.update(arm_data['counts'])
    for arm,info in arm_data['arms'].items():
        for k,v in info.items():
            if v is not None:
                row[arm+'.'+k]=float(v)
    for name,z in arm_data['comparisons'].items():
        tag=name.replace('-','_minus_')
        def fields(stem,stats):
            for k,v in stats.items():
                if k=='bounds':
                    row[stem+'.lo95'],row[stem+'.hi95']=v
                elif isinstance(v,(float,int)):
                    row[stem+'.'+k]=float(v)
        fields(tag,z)
        if 'median' in z:
            fields(tag+'.median',z['median'])
    audit=read(L/'receipt.json')['audit'][item['key']]
    for k,v in audit.items():
        if isinstance(v,(int,float)):
            row[k]=v
    return row


def log():
    from research_factory.study_tracking import publish_study
    reg=read(L/'receipt.json')
    check(all(sha(L/k)==v for k,v in reg['outputs'].items()),'verified outputs')
    receipts=[]
    for item in read(L/'lock.json')['frames']:
        stats=metrics(item)
        handle='archive4-'+item['key']+'-v1'
        r=publish_study(P/'.local'/'tracking','P5-Characterization',handle,stats)
        check(r['verified']and r['metrics']==len(stats),'remote')
        receipts.append({k:r[k] for k in ('experiment','series','run','metrics','sha256','verified')})
        print(item['key'],r['experiment'],r['metrics'],r['verified'],flush=True)
    pin(L/'tracking.json',receipts)


if __name__=='__main__':
    log()
