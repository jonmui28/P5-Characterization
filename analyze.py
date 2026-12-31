"""Validate all archived actions against sealed truth before paired scoring. No policy fits here."""
from itertools import combinations
from pathlib import Path
from collections import Counter
import gzip
import argparse
import csv
import json
import hashlib
import numpy as np

base=Path(__file__).resolve().parent
arms=['C','B','S','J','B_shift','S_shift','J_shift']
rates=['bundle','extra']
versions=[f'HTEM{i}' for i in (6626,6650)]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(cond,reason):
    if not cond:
        raise ValueError(reason)


def wrap_json(path,obj):
    path.write_bytes((json.dumps(obj,indent=2,allow_nan=False,ensure_ascii=False)+'\n').encode())


def table(path,rows):
    with path.open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def rank_read(stream):
    while hdr:=stream.readline():
        h=json.loads(hdr)
        shape=h.pop('shape')
        data=np.frombuffer(stream.read(int(np.prod(shape))*8),dtype='<f8').reshape(shape)
        yield h,data


def inspect(run,hidden,stream):
    lib,rate,method,i=(run[k] for k in ('library','price','arm','start'))
    y=hidden[lib+'_y']
    n=len(y)
    starts=np.random.Generator(np.random.PCG64(51000+i)).choice(n,8,replace=False).tolist()
    steps=run['actions']
    purchases=[r['site']for r in steps]
    charge=2 if rate=='extra' and method!='C' else 1
    check(len(purchases)==len(set(purchases))==28//charge and purchases[:8]==starts,'coverage')
    check(run['spent']==28 and run['reserved']==2 and run['best_repeat']is None,'confirmation')
    check(run['state']=='first_reading_only' and not run['profile_failures'],'tier')
    nominees=sorted(purchases,key=lambda j:(-y[j],j))[:2]
    check(nominees==run['nominees'] and run['best_initial']==y[nominees[0]],'archive endpoint')
    blocks=[purchases[:8]]+[purchases[j:j+2] for j in range(8,len(steps),2)] if method!='C' else []
    check(len(blocks)==len(run['blocks']),'released block count')
    for b,(sites,(group,ads,donors)) in enumerate(zip(blocks,run['blocks'])):
        check(sorted(sites)==group==ads==sorted(donors),'block integrity')
        if method.endswith('_shift'):
            gen=np.random.Generator(np.random.PCG64(61000+100*i+b))
            while True:
                perm=gen.permutation(ads)
                if np.all(perm!=ads):
                    break
            check(donors==perm.tolist(),'assignment changed')
        else:
            check(ads==donors,'incorrect assignment')
    bought=[]
    moves=switches=comparable=0
    for t,event in enumerate(steps):
        site=event['site']
        count=0 if method=='C' else (8 if t==7 else 2 if t>7 and t%2==1 else 0)
        check(event['count']==(t+1)*charge and event['valid'] and event['delivered']==count,'charge/release')
        if t>=8:
            meta,r=next(stream)
            check((meta['library'],meta['price'],meta['arm'],meta['start'],meta['index'])==
                  (lib,rate,method,i,t),'decision label')
            ids=np.setdiff1d(np.arange(n),bought)
            check(np.array_equal(r[:,0],ids) and np.isfinite(r[:,:5]).all(),'candidate mask')
            check(site==ids[r[:,4].argmax()] and event['plain']==ids[r[:,6].argmax()],'acquisition')
            check(event['available']==(0 if method=='C' else t-t%2),'premature profile')
            check(np.all((r[:,3]>=0)&(r[:,3]<=1)),'boundary score')
            cent=np.mean(y[starts])
            scale=np.std(y[starts]) or 1
            check(np.allclose((r[:,1]-cent+r[:,2])/scale+r[:,3],r[:,4],atol=1e-8,rtol=1e-9),
                  'score recomputation')
            if method.startswith('S') or method.startswith('J'):
                if np.isfinite(r[:,5]).all():
                    alt=int(ids[r[:,5].argmax()])
                    check(alt==event['no_cov'] and event['cov_switch']==(site!=alt),'covariance check')
                    switches+=int(site!=alt)
                    comparable+=1
            if method=='C':
                check(site==event['plain'] and event['bonus']==0,'composition policy')
            moves+=int(site!=event['plain'])
        bought.append(site)
    return dict(library=lib,price=rate,arm=method,start=i,initial_best=float(max(y[starts])),
                maximum=float(y[nominees[0]]),count=len(purchases),reserved=run['reserved'],
                queries=run['spent'],different_from_plain=moves,adaptive=len(steps)-8,
                covariance_changed=switches,covariance_tests=comparable,
                ledger_digest=hashlib.sha256(json.dumps(run,sort_keys=True).encode()).hexdigest())


def contrast(values,ix):
    x=np.asarray(values,float)
    weight=x>0
    indicators=np.stack([x,weight,x==0,x<0],axis=1)
    low,high=np.percentile(indicators[ix].mean(axis=1),[2.5,97.5],axis=0)
    return dict(n=len(x),average=float(x.mean()),median=float(np.median(x)),
                wins=int(sum(x>0)),ties=int(sum(x==0)),losses=int(sum(x<0)),
                worst=float(min(x)),best=float(max(x)),lower=low[0],upper=high[0],
                win_lo=low[1],win_hi=high[1],tie_lo=low[2],tie_hi=high[2],
                loss_lo=low[3],loss_hi=high[3])


def summaries(rows,names):
    ix=np.random.Generator(np.random.PCG64(53001)).integers(0,20,(10000,20))
    summaries,contrasts,price_changes=[],[],[]
    for name in names:
        lookup={}
        for price in rates:
            for arm in arms:
                part=sorted([r for r in rows if (r['library'],r['price'],r['arm'])==(name,price,arm)],
                            key=lambda x:x['start'])
                check([r['start']for r in part]==list(range(1,21)), 'unpaired starts')
                values=np.array([r['maximum']for r in part])
                lookup[price,arm]=values
                summaries.append(dict(library=name,price=price,arm=arm,n=20,mean=values.mean(),
                    median=np.median(values),gain_from_start=np.mean([r['maximum']-r['initial_best']for r in part]),
                    actions=sum(r['adaptive']for r in part),changed=sum(r['different_from_plain']for r in part),
                    switched=sum(r['covariance_changed']for r in part),tested=sum(r['covariance_tests']for r in part)))
            for b,a in combinations(arms,2):
                contrasts.append(dict(library=name,price=price,difference=a+'-'+b,
                                    **contrast(lookup[price,a]-lookup[price,b],ix)))
        for arm in arms:
            delta=lookup['extra',arm]-lookup['bundle',arm]
            if arm=='C':
                check(not delta.any(),'pricing affected composition')
            price_changes.append(dict(library=name,arm=arm,**contrast(delta,ix)))
            check(np.all(delta<=0),'surcharge trajectory must be prefix')
    return summaries,contrasts,price_changes


def process():
    job=base/'.local/run'
    result,=job.glob('locust-*')
    lock=read(base/'execution.json')
    for file,key in lock['protocol'].items():
        check(digest(base/file)==key,file)
    for file,key in lock['inputs'].items():
        check(digest(job/file)==key,file)
    check(digest(job/'run.json')==lock['job_sha256'],'manifest')
    receipt=read(result/'_receipt.json')
    for output in lock['job']['outputs']:
        check(digest(result/output)==receipt['outputs'][output],output)
    rows=[]
    logs=json.load(gzip.open(result/'histories.json.gz'))
    histories={}
    with np.load(job/'locked.npz',allow_pickle=False) as data, gzip.open(result/'ranks.bin.gz') as matrix:
        sealed={name:data[name]for name in data.files}
        stream=rank_read(matrix)
        for r in logs:
            rows.append(inspect(r,sealed,stream))
            steps=r['actions']
            histories[r['library'],r['start'],r['arm'],r['price']]=steps
        check(not matrix.read(1),'unused decisions')
    check(len(histories)==len(rows)==560,'expected 560 campaigns')
    for library in versions:
        for index in range(1,21):
            for policy in arms:
                bundled=histories[library,index,policy,'bundle']
                charged=histories[library,index,policy,'extra']
                check([s['site']for s in charged]==[s['site']for s in bundled[:len(charged)]],'surcharge path')
    a,b,d=summaries(rows,versions)
    dest=base/'outcomes'
    dest.mkdir(exist_ok=True)
    table(dest/'starts.csv',rows)
    table(dest/'arms.csv',a)
    table(dest/'paired.csv',b)
    table(dest/'extra-minus-bundle.csv',d)
    valid=dict(job=receipt['slurm_job_id'],python=receipt['python'],outputs=receipt['outputs'],
               trajectories=len(rows),paid_ids=sum(r['count']for r in rows),adaptive=sum(r['adaptive']for r in rows),
               credits=sum(r['queries']for r in rows),idle=sum(r['reserved']for r in rows),
               status='validated',checks=['input and result digests','nominees against sealed readings',
                 'every candidate paid mask and ranking winner','cost schedule, shifts, release times',
                 'identical starts and prefix invariance','covariance-off choices','campaign endpoints'])
    wrap_json(dest/'custody.json',valid)
    explain=dict(endpoint='Secondary maximum purchased initial conductivity S/cm at 28 charged credits with 2 extra reserved. All 560 histories have zero independent repeat records exposed. No eligible primary confirmation. Distinct eligible site results only; no simulated data in this arm.',
        design='B boundary weighting, S shared GP, J both, C composition. Suffix _shift means blocked derangement. Rates bundle and extra. Winners are acquired site maxima, positive advantage favors first term. average = mean delta, lower and upper nominal paired bootstraps over 20 random starts. Starts are not independent films. Primary prespecified was confirmed J-C at bundle, unavailable. All reported initial contrasts exploratory.',
        limits='Two complete recorded pools selected from a limited cohort screen, with library-level nominal convention, not proof of attempt completeness or verified room temperature with exact probe registration. All exposure flags, provenance exceptions and possible selection remain. Extra pricing mechanical, no real dollars. Schedules use identical optimized sequences truncated for cost. No synthetic effect or transfer proof.',
        decisions='changed counts versus reference composition score on identical own paid history, switched counts with shared covariance zeroed holding fitted outputs and boundary constant. Test if scoring actually changes IDs. A change need not be an improvement.')
    highlights=[{k:v for k,v in q.items()if k in ('library','price','difference','average','lower','upper','wins','losses','ties')}
                for q in b if q['difference'] in ('J-C','B-C','S-C','J_shift-J','B_shift-B','S_shift-S','J-B','J-S')]
    wrap_json(dest/'packet.json',dict(archive=explain,checks=valid,contrasts=dict(selected=highlights),
                decisions=dict(arms=[dict(x) for x in a if not x['arm'].endswith('_shift')])))
    print('Audit',valid['trajectories'],valid['adaptive'],valid['credits'],valid['idle'])
    for x in b:
        if x['difference']=='J-C':
            print(x['library'],x['price'],round(x['average'],5),x['wins'],x['ties'],x['losses'])


if __name__=='__main__':
    process()
