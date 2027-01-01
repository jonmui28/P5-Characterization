"""Audit prior predictions on their logged histories. No new trajectories or tuning."""
from pathlib import Path
import json
import gzip
import numpy as np
import sys

D=Path(__file__).resolve().parent
P=D.parent
sys.path[:0]=[str(D),str(P/'replication'),str(P),str(P/'scale')]
import experiment as gp
from generate import draw, starts, sha, check, MAPS, random
import audit
from stage import read,decode,protocol


def only_past(row,values,profiles,k,config):
    """Refit from each committed prefix. Never ask the optimizer to make a new purchase."""
    arm=row['arm']
    delegate='C' if arm=='C'else config['model']
    delegate+='_shift' if arm=='D'else ''
    fitted=gp.Policy(delegate,k.copy())
    visible=gp.Service(values,profiles if arm!='C'else None,None,delegate,'bundle',row['slot'])
    sites=[]
    for t,(idx,available,amount,credits,note)in enumerate(row['history']):
        check(list(fitted.y)==sites and len(fitted.features)==available,'retained inputs')
        if t>=8:
            recommended,_,ranks=fitted.choose()
            eligible=np.setdiff1d(np.arange(231),sites)
            check(np.array_equal(ranks[:,0],eligible),'mask')
            check(recommended==eligible[ranks[:,4].argmax()],'proposal')
            if arm=='C':
                check(idx==recommended,'composition')
            else:
                baseline,shared,mu,joint,enabled=note
                paid=np.array(sites)
                ys=(values[paid]-fitted.mean)/fitted.sd
                mean,sd=gp.predict(fitted.k,paid,eligible,ys)
                rank=np.searchsorted(eligible,idx)
                check(eligible[(mean+sd).argmax()]==baseline and recommended==shared,'proposals')
                check(abs(mean[rank]*fitted.sd+fitted.mean-mu)<1e-7 and abs(ranks[rank,1]-joint)<1e-7,'forecasts')
        sites.append(idx)
        target,released=visible.purchase(idx)
        check(amount==len(released),'unmask')
        fitted.update(idx,target,released)
    check(visible.blocks==row['blocks'] and not visible.pending,'released donors')


def validate():
    gp.BUDGET=32
    gp.REPEATS=0
    grant=read(D/'campaign.json')
    for p in protocol():
        check(sha(p)==grant['files'][p.relative_to(P).as_posix()],'protocol')
    check(read(D/'5/seal.json')['selection']==read(D/'3/seal.json')['selection'],'retest')
    evidence={}
    seen=set()
    library_seeds=set()
    start_seeds=set()
    for n in range(1,6):
        h=D/str(n)
        lock=read(h/'seal.json')
        receipt=read(h/'receipt.json')
        check(sha(h/'seal.json')==receipt['seal'],'lock')
        for name,val in lock['protocol'].items():
            check(sha(P/name)==val,'registered '+name)
        for name,val in receipt['outputs'].items():
            check(sha(h/name)==val,'returned '+name)
        count=40 if n==5 else 20
        total=0
        with gzip.open(h/'purchases.json.gz','rt',encoding='utf8')as stream:
            for g in range(5*count):
                idx=10000*n+g
                check(idx not in seen,'reused draw')
                seen.add(idx)
                library_seeds.add(200000+idx)
                lib=draw(idx)
                k=gp.kernel(lib['sites'])
                for r in range(2):
                    start_seeds.add(300000+2*idx+r)
                    for arm in 'CUGD':
                        row=json.loads(next(stream))
                        check(row['arm']==arm and row['library']==g and row['start']==r,'alignment')
                        check([a[0] for a in row['history'][:8]]==starts(idx,r),'seed')
                        only_past(row,lib['initial'],lib['profiles'],k,lock['selection'])
                        total+=len(row['history'])
                if g%40==39:
                    print('checked',n,g+1,flush=True)
            check(next(stream,None)is None and total==lock['attempts'],'history count')
        evidence['round'+str(n)]=dict(seal=receipt['seal'],arm_histories=total//32,paid=total,
            proposals=total//32*24,forecast_pairs=total//32*18,selection=lock['selection'])
    check(len(library_seeds)==600 and len(start_seeds)==1200 and library_seeds.isdisjoint(start_seeds),'streams')
    evidence['scope']=dict(kind='synthetic record audit',
        design='Locks match original code, roles, history, seal, review and Locust output hashes. Each tentative recommendation and stored forecast was recomputed on previously paid rows only. These are retrospective record checks, no new trajectories.',
        matching='600 unique generator draws, 1200 distinct start streams, no reuse across stages. 200/400 of these respectively in fifth. Model parameters matched round 3. All 153600 site bills reconciled. Two independent starts per library conditional on shared readings.',
        limits='Receipt consistency and numerical reproducibility cannot prove human ignorance or an externally witnessed timestamp. Counts of contrasts do not establish a materials advantage.')
    dst=D/'forecast-audit.json'
    payload=(json.dumps(evidence,indent=2)+'\n').encode()
    if dst.exists():
        check(dst.read_bytes()==payload,'changed receipt')
    else:
        dst.write_bytes(payload)


if __name__=='__main__':
    validate()
