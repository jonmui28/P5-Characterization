"""Exploratory release diagnostics from committed histories only. No policy simulation."""
import csv
import gzip
import json
import numpy as np
from pathlib import Path
import sys

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'replication'))
from generate import draw, check, MAPS


def run(n):
    h=D/str(n)
    control=json.loads((h/'seal.json').read_bytes())['selection']
    out=[]
    with gzip.open(h/'purchases.json.gz','rt',encoding='utf8')as log:
        library=None
        starts={}
        for trace in map(json.loads,log):
            if trace['draw_id']!=library:
                library=trace['draw_id']
                initial=draw(library)['initial']
            arm=trace['arm']
            actions=trace['history']
            ids=[a[0] for a in actions]
            if arm=='C':
                starts[trace['slot']]=ids
            if arm not in ('G','D'):
                continue
            errors=[]
            pass_zero=[]
            authorized=[]
            changed=[]
            ratio=[]
            for t,(site,_,_,_,record)in enumerate(actions[8:]):
                comp,both,cm,sm,yes=record
                if len(errors)>=control['warm']:
                    w=control['window']
                    a,b=np.mean(errors if w=='all' else errors[-int(w):],axis=0)
                    check(a>0,'denominator')
                    pass_zero.append(int(b<a))
                    ratio.append(1-b/a)
                authorized.append(yes)
                changed.append(site!=comp)
                error=np.abs([cm-initial[site],sm-initial[site]])
                errors.append(error if control['loss']=='MAE'else error**2)
            first_change=next((i+9 for i,x in enumerate(changed)if x),None)
            other=starts[trace['slot']]
            out.append(dict(round=n,family=trace['family'],library=trace['library'],start=trace['start'],
                arm=arm,gate_open=sum(authorized),direct_changes=sum(changed),
                first_change=first_change,any_lower_loss=int(any(pass_zero)),
                best_relative_reduction=max(ratio),different_path=int(ids!=other),
                different_set=int(set(ids)!=set(other)),unique_vs_C=len(set(ids)-set(other))))
    with (h/'decisions.csv').open('w',newline='',encoding='utf8')as stream:
        writer=csv.DictWriter(stream,list(out[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
    gated=[r for r in out if r['arm']=='G']
    print(n,len(gated),*[sum(row[k]for row in gated)for k in
        ['any_lower_loss','gate_open','direct_changes','different_path','different_set']],
        round(max(row['best_relative_reduction']for row in gated),6))


if __name__=='__main__':
    for n in range(1,6):
        run(n)
