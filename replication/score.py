"""Unblind sealed campaigns only after full custody checks. Units are simulated."""
from pathlib import Path
import csv
import gzip
import itertools
import json
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import experiment as old
from generate import MAPS,ARMS,LIBRARIES,STARTS,TOTAL,BUDGET,check,draw,starts,random,sha

ROOT=Path(__file__).resolve().parent
COLUMNS=('best','first','second','repeat1','repeat2','identified','regret','found','named')
MARGIN=1.


def save(path,value):
    path.write_bytes((json.dumps(value,indent=2,allow_nan=False,default=lambda x:x.item())+'\n').encode())


def table(path,rows):
    with path.open('w',encoding='utf8',newline='')as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def audit(row,g,r,arm,first):
    check((row['library'],row['start'],row['arm'])==(g,r,arm),'matched start')
    actions=row['actions']
    ids=[a[0]for a in actions]
    check(len(ids)==len(set(ids))==BUDGET and ids[:8]==starts(g,r),'starts/count')
    check(min(ids)>=0 and max(ids)<231 and np.isfinite(first[ids]).all(),'eligibility')
    ordered=sorted(ids,key=lambda i:(-first[i],i))
    check(row['nominees']==ordered[:2],'nominees')
    paid=[]
    blocks=iter(row['blocks'])
    matrices=iter(row['matrices'])
    for t,(site,n,bonus,scale,spent,release)in enumerate(actions):
        check(spent==t+1 and n==len(paid),'credits or early release')
        check(0<=bonus<=1 and (not bonus or arm in ('B','J','RB','B_shift','J_shift')),'bonus')
        if scale is not None:
            check(t>=8 and np.isfinite(scale),'marginal')
        if t>=8 and arm in ('R','RB'):
            check(scale==before,'stale fit')
        fresh=0
        if arm!='C'and t>=7 and t%2:
            fresh=8 if t==7 else 2
            batch=sorted(ids[t+1-fresh:t+1])
            donors=old.derange(batch,1000+2*g+r,(t-7)//2) if arm.endswith('_shift')else batch
            check(next(blocks)==[batch,batch,donors] and sorted(donors)==batch,'derangement')
            paid+=batch
        check(fresh==release,'release schedule')
        if arm in ('R','RB') and t>=7:
            step,pairs,matrix,off=next(matrices)
            check(step==t+1 and pairs==len(paid),'covariance clock')
            on=np.array(matrix)
            on[0,1:]=0
            on[1:,0]=0
            check(np.array_equal(on,off),'mask')
            before=off[0][0]
    check(next(blocks,None)is None and next(matrices,None)is None,'log suffix')
    return ids


def score_library(g,lib,runs):
    first=lib['initial']
    roster={}
    for r,arm in itertools.product(range(STARTS),ARMS):
        row=next(runs)
        ids=audit(row,g,r,arm,first)
        roster[r,arm]=(ids,row['nominees'])
    truth=lib['truth']
    reread=lib['repeat']
    top=float(truth.max())
    result=[]
    for (r,arm),(ids,nominees) in roster.items():
        best=float(max(truth[ids]))
        chosen,runner=nominees
        initial_best=float(max(truth[ids[:8]]))
        result.append(dict(stratum=MAPS[g//LIBRARIES],library=g,start=r,arm=arm,
            optimum=top,start_room=top-initial_best,best=best,regret=top-best,
            found=int(top==best),id1=chosen,id2=runner,first=first[chosen],
            first2=first[runner],identified=top-truth[chosen],named=int(top==truth[chosen]),
            repeat1=reread[chosen],repeat2=reread[runner],second=max(reread[nominees]),
            repeat_winner=min(nominees,key=lambda i:(-reread[i],i)),tie_repeat=int(reread[chosen]==reread[runner]),
            recommendation_gap=best-truth[chosen],unique_purchases=len(ids)))
    return result


def limits(series):
    return np.percentile(series,[2.5,97.5])


def summarize(name,rows,indices):
    x={key:{arm:np.array([r[key]for r in rows if r['arm']==arm]).reshape(LIBRARIES,STARTS)
            for arm in ARMS} for key in COLUMNS+('start_room','recommendation_gap')}
    check(all(np.array_equal(x['start_room'][a],x['start_room']['C']) for a in ARMS),'starting room')
    def paired(y):
        means=y.mean(axis=1)
        return means.mean(),means[indices].mean(axis=1)
    policies=[]
    for arm in ARMS:
        stats=dict(stratum=name,arm=arm,slots=80,zero_eligible=0,one_eligible=0,two_eligible=80)
        for field,values in x.items():
            avg,distribution=paired(values[arm])
            lo,hi=limits(distribution)
            stats.update({field:avg,field+'_low':lo,field+'_high':hi})
        policies.append(stats)
    v=x['best']
    for left,right in ((('S','C'),[('S','R'),('R','C')]),(('J','C'),[('J','RB'),('RB','B'),('B','C')])):
        check(np.allclose(v[left[0]]-v[left[1]],sum(v[a]-v[b]for a,b in right),atol=1e-12,rtol=0),'identity')
    pairs=[]
    for ref,arm in itertools.combinations(ARMS,2):
        if ref.endswith('_shift') and arm in ('R','RB'):
            ref,arm=arm,ref
        d=v[arm]-v[ref]
        tie=d==0
        hit=x['regret'][ref]==0
        room=x['regret'][ref]
        start=x['start_room'][ref]==0
        check((tie & hit)[start].all(),'shared optimum')
        stats=dict(stratum=name,contrast=arm+'-'+ref,n=80,libraries=40,
            worst_loss=max(0.,-d.min()),largest_gain=max(0.,d.max()),
            tie_mean=room[tie].mean() if tie.any()else None,
            tie_max=room[tie].max()if tie.any()else None)
        for key in COLUMNS:
            diff=x[key][arm]-x[key][ref]
            value,boot=paired(diff)
            lo,hi=limits(boot)
            stats.update({key:value,key+'_low':lo,key+'_high':hi})
            if key=='best':
                stats['lower99'],stats['upper99']=np.percentile(boot,[.5,99.5])
        events=dict(wins=d>0,ties=tie,losses=d<0,both_hit=tie&hit,both_miss=tie&~hit,
                    starting_hit=tie&start,tie_room=tie&(room>MARGIN),harm=d<=-MARGIN,gain=d>=MARGIN)
        for label,mask in events.items():
            rate,boot=paired(mask)
            lo,hi=limits(boot)
            stats.update({label:int(mask.sum()),label+'_pct':100*rate,
                          label+'_low_pct':100*lo,label+'_high_pct':100*hi})
            if label in ('both_hit','both_miss','starting_hit','tie_room'):
                stats[label+'_pct_ties']=100*mask.sum()/tie.sum() if tie.any() else None

        for key,signal in [('mean_room',room),('hit_share',hit),('miss_share',~hit),
                           ('starting_share',start),('large_room_share',room>MARGIN)]:
            num=np.where(tie,signal,0).sum(axis=1)
            den=tie.sum(axis=1)
            numerators=num[indices].sum(axis=1)
            denominators=den[indices].sum(axis=1)
            present=denominators>0
            lo=hi=None
            if present.any():
                lo,hi=limits(numerators[present]/denominators[present])
            stats[key+'_low']=lo
            stats[key+'_high']=hi
            stats[key+'_empty']=int((~present).sum())
        pairs.append(stats)
    return policies,pairs


def read_runs(path):
    with gzip.open(path,'rt',encoding='utf8')as f:
        for line in f:
            yield json.loads(line)


def analyze(job,dest):
    sealed=json.loads((job/'libraries.json').read_bytes())
    check(sealed['seal']==sha(ROOT/'seal.json') and sealed['runs']==TOTAL//BUDGET,'execution')
    config=json.loads((ROOT/'seal.json').read_bytes())
    for name,h in config['scripts'].items():
        check(sha(ROOT/name)==h,'input '+name)
    for name in MAPS:
        check(sha(job/(name+'.json.gz'))==sealed['logs'][name],'sealed outcomes')
    check(len(sealed['fixture_hashes'])==LIBRARIES*len(MAPS),'fixture count')
    check(sha(job/'vault.npy')==sealed['vault'],'custody')
    vault=np.load(job/'vault.npy',allow_pickle=False)
    check(vault.shape==(200,3,231),'vault shape')
    runs=[]
    policies=[]
    comparisons=[]
    rng=random(900032)
    for j,name in enumerate(MAPS):
        stream=read_runs(job/(name+'.json.gz'))
        segment=[]
        for g in range(j*LIBRARIES,(j+1)*LIBRARIES):
            data=draw(g)
            labels=sealed['fixture_hashes'][g]
            for k,expected in zip(('truth','initial','repeat'),vault[g]):
                check(np.allclose(data[k],expected,rtol=0,atol=1e-11),'regeneration '+k)
                data[k]=expected
            ids=fingerprint(data)
            for key in ('truth','initial','repeat','permutation'):
                check(ids[key]==labels[key],'sealed '+key)
            segment.extend(score_library(g,data,stream))
        check(next(stream,None)is None,'extra histories')
        indices=rng.integers(0,LIBRARIES,size=(10000,LIBRARIES))
        per_arm,contrasts=summarize(name,segment,indices)
        policies+=per_arm
        comparisons+=contrasts
        runs+=segment
    check(len(comparisons)==180 and len(runs)==3600,'campaign size')
    dest.mkdir(exist_ok=True,parents=True)
    table(dest/'runs.csv',runs)
    table(dest/'arms.csv',policies)
    table(dest/'paired.csv',comparisons)
    fields=('contrast','best','best_low','best_high','lower99','upper99','wins','ties','losses',
            'both_hit','both_miss','starting_hit','tie_mean','tie_max','tie_room','harm','gain',
            'worst_loss','largest_gain','identified','first','repeat1','second')
    focus=['J-C','J-RB','RB-B','B-C','S-C','S-R','R-C','J-B','J-S','J-J_shift','S-S_shift','B-B_shift']
    evidence=dict(custody=dict(source='synthetic',strata=list(MAPS),libraries_per_group=40,starts=2,
          campaigns=len(runs),attempts=TOTAL,adaptive=86400,pairs=180,attempts_per_run=32,
          profiles=102400,repeats=7200,eligibility='32 unique valid readings in every arm, no failures. All paired endpoints have 80/80.'),
          conventions=dict(primary='J minus C in highest paid latent score in simulated S/cm. Positive favors J. best_low/high 95%, lower99/upper99 99% paired library percentile intervals. No pooling or threshold.',
          audit='Same 8 seeds for 9 arms per start. Paid blocks, donors, marginal fits, nominees and decompositions checked. Covariance-off policies follow own histories.',
          definitions='Both_hit and both_miss partition exact best ties. tie_room counts tied pairs >1 from optimum. harm and gain count differences at most -1 and at least +1, respectively. worst_loss is positive magnitude. first is max first, repeat1 reads top nominee, second is historical better of two repeats. identified is latent regret of rank 1, smaller better. All nonprimary contrasts exploratory.'))
    for name in MAPS:
        chosen={r['contrast']:r for r in comparisons if r['stratum']==name}
        cut=lambda row,keys:{k:round(float(row[k]),6)if isinstance(row[k],(float,np.floating))else row[k] for k in keys}
        evidence[name]=dict(contrasts=[cut(chosen[k],fields if k=='J-C' else fields[:4]+('wins','ties','losses','harm','gain','identified'))for k in focus],
            policies=[cut(r,['arm','best','regret','found','identified','named','recommendation_gap'])for r in policies if r['stratum']==name])
        z=chosen['J-C']
        print(name,*[round(float(z[k]),5)for k in ('best','best_low','best_high','lower99','upper99','wins','ties','losses','both_hit','tie_room','harm','gain')])
    save(dest/'evidence.json',evidence)


if __name__=='__main__':
    import sys
    analyze(Path(sys.argv[1]),Path(sys.argv[2]))
