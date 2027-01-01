"""Observed paired harm counts. Descriptive check of the locked 1-unit downside."""
from pathlib import Path
import csv
import numpy as np
import json

D=Path(__file__).resolve().parent


def summarize():
    result=[]
    for i in range(1,6):
        h=D/str(i)
        with (h/'runs.csv').open(encoding='utf8')as src:
            rows=list(csv.DictReader(src))
        study=json.loads((h/'summary.json').read_bytes())
        rng=np.random.Generator(np.random.PCG64(810000+i))
        for family in study['custody']['families']:
            scores={(int(r['library']),int(r['start']),r['arm']):float(r['best']) for r in rows if r['family']==family}
            keys=sorted((g,r) for g,r,a in scores if a=='C')
            events=[]
            for g,r in keys:
                old=scores[g,r,'U']-scores[g,r,'C']<=-1.
                gate=scores[g,r,'G']-scores[g,r,'C']<=-1.
                events.append((old,gate))
            freq=[events.count(key) for key in ((True,False),(False,True),(True,True),(False,False))]
            ungated_only,gated_only,both,neither=freq
            recorded=study[family]['pairs']
            if not (len(keys)==(80 if i==5 else 40) and sum(freq)==len(keys) and
                    ungated_only+both==recorded['U-C']['loss_ge1'] and
                    gated_only+both==recorded['G-C']['loss_ge1']):
                raise ValueError('Pair identities or harm totals disagree')
            # The two starts of a library stay together in every resample.
            outcomes=np.asarray(events,int).reshape(-1,2,2)
            rates=outcomes.mean(axis=1)
            samples=rng.integers(0,len(rates),size=(10000,len(rates)))
            boots=rates[samples].mean(axis=1)
            intervals={}
            for title,proportions in zip(('U','G','G_minus_U'),(boots[:,0],boots[:,1],boots[:,1]-boots[:,0])):
                for k,v in zip(('lower99','lower95','upper95','upper99'),np.percentile(proportions,[.5,2.5,97.5,99.5])):
                    intervals[title+'_'+k+'_pct']=round(100*float(v),6)
            result.append(dict(round=i,family=family,matched=len(keys),
                ungated_only=ungated_only,gated_only=gated_only,both=both,neither=neither,
                affected_U=int((rates[:,0]>0).sum()),affected_G=int((rates[:,1]>0).sum()),**intervals))
        print(i,'counts: U only, G only, both, neither',
               [sum(q[key]for q in result[-5:])for key in ('ungated_only','gated_only','both','neither')])
    with (D/'paired-harm.csv').open('w',encoding='utf8',newline='')as dst:
        out=csv.DictWriter(dst,fieldnames=list(result[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(result)


if __name__=='__main__':
    summarize()
