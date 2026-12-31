"""Post-run secondary diagnostics on purchased actions. Do not pass back to the optimizer."""
from analyze import (base,check,digest,read,table,versions,arms,rates)
import numpy as np
import gzip,json,itertools



def posthoc():
    dest=base/'outcomes'
    custody=read(dest/'custody.json')
    folder,=(base/'.local/run').glob('locust-*')
    raw=folder/'histories.json.gz'
    check(custody['outputs'][raw.name]==digest(raw),'history seal')
    data=base/'.local/run/locked.npz'
    check(digest(data)==read(base/'execution.json')['inputs']['locked.npz'],'sealed')
    studies=json.load(gzip.open(raw))
    tests=[]
    summary=[]
    masked={}
    with np.load(data,allow_pickle=False) as bank:
        for r in studies:
            label,arm,rate,slot=(r[k]for k in ('library','arm','price','start'))
            y=bank[label+'_y']
            steps=r['actions']
            seen=[entry['site'] for entry in steps]
            paid=y[seen]
            inc=np.maximum.accumulate(paid)
            price=r['spent']//len(paid)
            current=inc[7]
            actions=[s['site']for s in steps[8:]]
            same=next((i+9 for i,(a,b) in enumerate(zip(actions,masked[label,slot,rate])) if a!=b),None) if arm!='C'else None
            if arm=='C':
                masked[label,slot,rate]=actions
            row=dict(library=label,price=rate,arm=arm,start=slot,
                     first_choice_split=same or '', archive_best_hit=int(np.isclose(max(y),inc[-1],rtol=0,atol=0)),
                     ceiling_in_starts=int(current==max(y)),first_best_on_path=int(inc.tolist().index(inc[-1])+1))
            for step in [10,20,30]:
                row['best_at_'+str(step)]=inc[min(len(inc),step//price)-1]
            tests.append(row)
        for lab in versions:
            for price,method in itertools.product(rates,arms):
                a=[r for r in tests if (r['library'],r['price'],r['arm'])==(lab,price,method)]
                summary.append(dict(library=lab,price=price,arm=method,
                  hit_in_first_eight=sum(x['ceiling_in_starts'] for x in a),hit_by_end=sum(x['archive_best_hit']for x in a),
                  diverged_from_C=sum(bool(x['first_choice_split']) for x in a),
                  **{'mean_best_by_'+str(t):np.mean([x['best_at_'+str(t)]for x in a])for t in (10,20,30)}))
    table(dest/'diagnostics.csv',summary)
    table(dest/'diagnostics-pairs.csv',tests)
    for s in summary:
        if s['arm']in ('C','J'):
            print(s['library'],s['price'],s['arm'],s['hit_in_first_eight'],s['hit_by_end'],s['diverged_from_C'],
                  round(s['mean_best_by_10'],6),round(s['mean_best_by_20'],6))


if __name__=='__main__':
    posthoc()
