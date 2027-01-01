"""Single-core Locust payload. All data are generated, all policies are frozen."""
from pathlib import Path
import csv
import gzip
import io
import json
from itertools import product
from hashlib import sha256
import numpy as np

import experiment as gp
from account import CompositionAccount
from generate import MAPS, draw, starts, check, random, sha

ROOT=Path(__file__).resolve().parent
ARMS=('C','U','G','D')
BUDGET=32


def permit(errors,pick):
    if len(errors)<pick['warm']:
        return False
    stop=pick['window']
    recent=errors if stop=='all' else errors[-int(stop):]
    plain,shared=np.mean(recent,axis=0)
    return bool(shared<(1-pick['margin'])*plain)


def propose(model,pick,arm,errors):
    """Compute both forecasts before the selected site's first reading."""
    recommended,_,rows=model.choose()
    candidates=rows[:,0].astype(int)
    paid=np.array(list(model.y))
    check(np.array_equal(candidates,np.setdiff1d(np.arange(231),paid)),'mask')
    check(recommended==candidates[rows[:,4].argmax()],'archived ranking')
    if arm=='C':
        return int(recommended),None
    standardized=(np.asarray(list(model.y.values()))-model.mean)/model.sd
    plain,spread=gp.predict(model.k,paid,candidates,standardized)
    check(np.allclose(plain+spread,rows[:,6]),'composition GP')
    base=int(candidates[(plain+spread).argmax()])
    enabled=arm=='U' or permit(errors,pick)
    site=int(recommended) if enabled else base
    index=int(np.searchsorted(candidates,site))
    mu=float(model.mean+model.sd*plain[index])
    joint=float(rows[index,1])
    return site,[base,int(recommended),mu,joint,enabled]


def campaign(values,spectra,kernel,arm,slot,seed,pick):
    ledger=CompositionAccount()
    delegate='C' if arm=='C' else pick['model']
    role=delegate+'_shift' if arm=='D' else delegate
    service=gp.Service(values,spectra if arm!='C' else None,None,role,'bundle',slot)
    model=gp.Policy(role,kernel.copy())
    history=[]
    errors=[]
    for t in range(BUDGET):
        if t<8:
            site=seed[t]
            forecasts=None
        else:
            site,forecasts=propose(model,pick,arm,errors)
        ledger.acquire(site,site)
        if arm!='C':
            ledger.characterize(site,site,('profile',))
        value,released=service.purchase(site)
        check(np.isfinite(value) and not set(model.features).intersection(released),'release')
        before=len(model.features)
        if forecasts is not None:
            residual=np.abs(np.asarray(forecasts[2:4])-value)
            errors.append(residual if pick['loss']=='MAE'else residual**2)
        model.update(site,value,released)
        history.append([site,before,len(released),ledger.spent,forecasts])
    check(ledger.closed()and service.credits==BUDGET and not service.pending,'tariff')
    nominees=sorted(model.y,key=lambda i:(-model.y[i],i))[:2]
    return dict(history=history,blocks=service.blocks,nominees=nominees)


def audit(row,first,pick):
    ids=[]
    donors=iter(row['blocks'])
    visible=0
    enabled=swaps=disagree=0
    errors=[]
    original=starts(row['draw_id'],row['start'])
    arm=row['arm']
    for t,(site,available,size,charge,note) in enumerate(row['history']):
        check(available==visible and charge==t+1 and int(site) not in ids and 0<=site<231,'pay first')
        if t<8:
            check(original[t]==site and note is None,'common start')
        elif arm!='C':
            plain,shared,a,b,use=note
            check(plain not in ids and shared not in ids and np.isfinite([a,b]).all(),'holdout')
            # Reconstruct the gate with previously committed predictions and observed first labels.
            history=errors if pick['window']=='all' else errors[-int(pick['window']):]
            losses=np.asarray(history)
            ok=arm=='U' or (len(errors)>=pick['warm'] and losses[:,1].mean()<(1-pick['margin'])*losses[:,0].mean())
            check(use==ok and site==(shared if ok else plain),'adaptive mask')
            err=abs(np.array([a,b])-first[site])
            errors.append(err if pick['loss']=='MAE'else err*err)
            enabled+=int(use)
            swaps+=int(plain!=site)
            disagree+=int(plain!=shared)
        else:
            check(note is None,'unexpected input')
        ids.append(site)
        due=0
        if arm!='C' and t>=7 and t%2:
            due=8 if t==7 else 2
            batch=sorted(ids[-due:])
            donors_now=gp.derange(batch,row['slot'],(t-7)//2) if arm=='D' else batch
            check(next(donors)==[batch,batch,donors_now],'profile assignment')
            check(sorted(donors_now)==batch and (arm!='D' or all(a!=b for a,b in zip(batch,donors_now))),'donors')
        check(size==due,'release timing')
        visible+=due
    check(len(ids)==len(set(ids))==BUDGET and next(donors,None)is None,'sites')
    check(row['nominees']==sorted(ids,key=lambda i:(-first[i],i))[:2],'repeat nominees')
    return ids,enabled,swaps,disagree


def metrics(truth,initial,repeat,trace,pick):
    ids,enabled,swaps,disagree=audit(trace,initial,pick)
    top=trace['nominees']
    best=max(truth[ids])
    optimum=max(truth)
    return dict(best=best,regret=optimum-best,hit=int(best==optimum),
                named_regret=optimum-truth[top[0]],named=int(truth[top[0]]==optimum),
                best_first=max(initial[ids]),nominee_repeat=repeat[top[0]],best_repeat=max(repeat[top]),
                enabled=enabled,swaps=swaps,disagreements=disagree,opening=optimum-max(truth[ids[:8]]),
                first_id=top[0],second_id=top[1],purchases=len(ids))


def summarize(rows,n,name,total,rng):
    from collections import Counter
    check(len(rows)==total*2*len(ARMS),'family size')
    def values(arm,key):
        return np.array([row[key]for row in rows if row['arm']==arm]).reshape(total,2)
    indices=rng.integers(0,total,size=(10000,total))
    def distribution(vector):
        by_library=vector.mean(axis=1)
        return by_library[indices].mean(axis=1)
    arms={}
    for arm in ARMS:
        arms[arm]={k:float(values(arm,k).mean())for k in ('best','regret','hit','named_regret','named','enabled','swaps','disagreements','opening','nominee_repeat','best_repeat')}
    results={}
    for first,second in [('G','C'),('G','U'),('G','D'),('U','C'),('D','C'),('U','D')]:
        delta=values(first,'best')-values(second,'best')
        tie=delta==0
        room=values(second,'regret')
        draws=distribution(delta)
        limits=np.percentile(draws,[.5,2.5,97.5,99.5])
        entry=dict(mean=float(delta.mean()),bounds=limits.tolist(),wins=int((delta>0).sum()),ties=int(tie.sum()),
                   losses=int((delta<0).sum()),both_optimal=int((tie&(room==0)).sum()),both_miss=int((tie&(room>0)).sum()),
                   tied_gap_gt1=int((tie&(room>1)).sum()),loss_ge1=int((delta<=-1).sum()),gain_ge1=int((delta>=1).sum()),
                   worst_loss=float(max(0.,-delta.min())),largest_gain=float(max(0.,delta.max())))
        for k in ('named_regret','hit','best_first','nominee_repeat','best_repeat'):
            diff=values(first,k)-values(second,k)
            entry[k]=float(diff.mean())
        results[first+'-'+second]=entry
    return dict(arms=arms,pairs=results)


def store(path,data):
    path.write_bytes((json.dumps(data,sort_keys=True,indent=2,allow_nan=False,default=lambda v:v.item())+'\n').encode())


def execute():
    spec=json.loads((ROOT/'seal.json').read_bytes())
    for name,h in spec['scripts'].items():
        check(sha(ROOT/name)==h,'input changed '+name)
    n=spec['round']
    pick=spec['selection']
    count=40 if n==5 else 20
    gp.BUDGET=32
    gp.REPEATS=0
    sealed=[]
    draws=[]
    with gzip.open(ROOT/'purchases.json.gz','wt',encoding='utf8',compresslevel=4)as file:
        for group,name in enumerate(MAPS):
            for j in range(count):
                g=group*count+j
                index=10000*n+g
                data=draw(index)
                kernel=gp.kernel(data['sites'])
                draws.append(data)
                for r in (0,1):
                    seed=starts(index,r)
                    for arm in ARMS:
                        trace=campaign(data['initial'],data['profiles'],kernel,arm,1000+2*index+r,seed,pick)
                        trace.update(family=name,library=g,draw_id=index,start=r,slot=1000+2*index+r,arm=arm)
                        sealed.append(trace)
                        file.write(json.dumps(trace,allow_nan=False,default=lambda v:v.item())+'\n')
            print(name,len(sealed),flush=True)
    check(len(sealed)*32==spec['attempts'],'attempt budget')
    # Scoring starts only after all paths and both nominees are fixed.
    runs=[]
    for path in sealed:
        data=draws[path['library']]
        row=metrics(data['truth'],data['initial'],data['repeat'],path,pick)
        runs.append(dict(family=path['family'],library=path['library'],start=path['start'],arm=path['arm'],**row))
    with (ROOT/'runs.csv').open('w',newline='',encoding='utf8')as out:
        writer=csv.DictWriter(out,list(runs[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(runs)
    summary=dict(custody=dict(kind='synthetic',round=n,arms=list(ARMS),families=list(MAPS),libraries=count*5,
        campaigns=len(runs),attempts=32*len(runs),starts=2,seed_count=8,adaptive=24,profiles=32*len(runs)*3//4,
        attempts_per_arm=32,seal=sha(ROOT/'seal.json'),traces=sha(ROOT/'purchases.json.gz'),scores=sha(ROOT/'runs.csv')),
        selection=pick,definitions=dict(unit='Simulated S/cm. No measured labels.',
        meaning='Delta is first minus second in highest bought latent value. Harm/loss_ge1 is worse by at least 1. Smaller named_regret is better. enabled and swaps are averages per 24 adaptive decisions. U always uses selected model. D shifts profiles. G uses gate. C composition GP only.',
        intervals='bounds [lower99,lower95,upper95,upper99] from 10000 draws over independent libraries averaging both matched starts. Family-specific; no equivalence, no pooling. Rounds 1-4 exploratory. Only round 5 tests a frozen rule on untouched libraries.'))
    rng=random(810000+n)
    for name in MAPS:
        summary[name]=summarize([x for x in runs if x['family']==name],n,name,count,rng)
    store(ROOT/'summary.json',summary)


if __name__=='__main__':
    execute()
