"""Use factory installation tracking and verify each remote run. Aggregate metrics only."""
import csv
import json
import hashlib
from pathlib import Path
from research_factory.study_tracking import publish_study

study=Path(__file__).resolve().parent
data=study/'outcomes'
read=lambda n:json.loads((data/n).read_bytes())
audit=read('custody.json')
if audit['status']!='validated':
    raise ValueError('Unverified job')
public=[]
with (data/'arms.csv').open(encoding='utf8')as f:
    arms=list(csv.DictReader(f))
with (data/'paired.csv').open(encoding='utf8')as f:
    diffs=list(csv.DictReader(f))
for label,price in sorted({(r['library'],r['price']) for r in arms}):
    stats=dict(confirmed=0,starts=20,credits_per_policy=30,repeat_credits_unspent=2)
    selected=[a for a in arms if a['library']==label and a['price']==price]
    links=[a for a in diffs if a['library']==label and a['price']==price]
    assert len(selected)==7 and len(links)==21
    for s in selected:
        for k in ('mean','median','actions','changed','tested','switched','gain_from_start'):
            stats[s['arm']+'.'+k]=float(s[k])
    for d in links:
        stem=d['difference'].replace('-','_minus_')
        for k in ('average','wins','ties','losses','lower','upper'):
            stats[stem+'.'+k]=float(d[k])
    log=publish_study(study/'.local'/'tracking','P5-Characterization',label+'-'+price+'-v1',stats)
    assert log['verified'] and log['metrics']==len(stats)
    public.append({k:log[k]for k in ('experiment','series','run','metrics','sha256','verified')})
    print(label,price,log['verified'],flush=True)
(data/'tracking.json').write_bytes((json.dumps(public,indent=2)+'\n').encode('utf8'))
