"""Offline verification of every paid site, gate decision, nominee and family comparison."""
from pathlib import Path
from collections import defaultdict
import sys
import csv
import json
import gzip
import numpy as np

D=Path(__file__).resolve().parent
P=D.parent
sys.path[:0]=[str(D),str(P/'replication'),str(P),str(P/'scale')]
from generate import MAPS, draw, starts, check, random, sha
from stage import accepted, decode, protocol, read
import experiment as gp


def replay(n,previous,models,*,require_review=True):
    base=D/str(n)
    receipt=read(base/'receipt.json')
    lock=read(base/'seal.json')
    config=lock['selection']
    data=read(base/'summary.json')
    custody=data['custody']
    grant=read(D/'campaign.json')
    size=40 if n==5 else 20
    check(sha(base/'seal.json')==receipt['seal']==custody['seal'],'seal')
    check(lock['job']['plan_id']=='P5GatesR'+str(n),'identifier')
    for p,v in lock['protocol'].items():
        check(sha(P/p)==v,'change to '+p)
    for p in protocol():
        check(sha(p)==grant['files'][p.relative_to(P).as_posix()],'changed definition '+p.name)
    for name,val in receipt['outputs'].items():
        check(sha(base/name)==val,'changed Locust score '+name)
    check(decode(n)==config==data['selection'],'design drift')
    check((config in models)==(n==5),'holdout configuration')
    models.append(config)
    if require_review:
        check(accepted('learn'+str(n),'analysis') is not None,'unreviewed')
    check(grant['allocations'][n-1]==custody['attempts']==lock['attempts'],'gate budget')
    check(custody['campaigns']==size*40 and custody['profiles']==size*40*24,'profiles')
    if n>1:
        packet=read(base/'history.json')
        check(len(packet['previous'])==n-1,'missing inputs')
        for i,item in enumerate(packet['previous'],1):
            check(item['choice']==models[i-1] and
                  item['conclusion']==accepted('learn'+str(i),'analysis')['scientific_conclusion'],'history')
    with (base/'runs.csv').open(encoding='utf8') as stream:
        scores=list(csv.DictReader(stream))
    check(len(scores)==size*40,'campaign count')
    bootstrap=random(810000+n)
    with gzip.open(base/'purchases.json.gz','rt',encoding='utf8') as stream:
        records=iter(scores)
        for family,name in enumerate(MAPS):
            paired=defaultdict(list)
            for g in range(family*size,(family+1)*size):
                idx=10000*n+g
                check(idx not in previous,'library reused')
                previous.add(idx)
                lib=draw(idx)
                first=lib['initial']
                truth=lib['truth']
                for r in (0,1):
                    slot=1000+2*idx+r
                    for arm in 'CUGD':
                        row=json.loads(next(stream))
                        campaign=next(records)
                        check((row['arm'],row['family'],row['library'],row['start'],row['slot'])==(arm,name,g,r,slot),'pairing')
                        check((campaign['arm'],campaign['family'],int(campaign['library']),int(campaign['start']))==(arm,name,g,r),'score key')
                        selected=[]
                        error=[]
                        blocks=iter(row['blocks'])
                        acquired=opened=switches=0
                        for t,(site,seen,num,cost,p)in enumerate(row['history']):
                            check(cost==t+1 and site not in selected and 0<=site<231 and acquired==seen,'custody')
                            if t<8:
                                check(site==starts(idx,r)[t] and p is None,'seed')
                            elif arm=='C':
                                check(p is None and seen==0,'baseline')
                            else:
                                plain,combined,a,b,used=p
                                check(all(0<=x<231 and x not in selected for x in (plain,combined)),'candidate')
                                samples=error if config['window']=='all'else error[-int(config['window']):]
                                if len(error)>=config['warm']:
                                    left,right=np.array(samples).mean(0)
                                    passed=right<(1-config['margin'])*left
                                else:
                                    passed=False
                                check((arm=='U' or passed)==used and site==(combined if used else plain),'future information')
                                power=1 if config['loss']=='MAE'else 2
                                error.append([abs(first[site]-v)**power for v in (a,b)])
                                opened+=int(used)
                                switches+=int(site!=plain)
                            selected.append(site)
                            fresh=0
                            if arm!='C' and t>=7 and t%2:
                                fresh=8 if t==7 else 2
                                paid=sorted(selected[-fresh:])
                                donors=gp.derange(paid,slot,(t-7)//2) if arm=='D'else paid
                                check(next(blocks)==[paid,paid,donors],'linkage')
                            check(fresh==num,'schedule')
                            acquired+=fresh
                        check(len(selected)==32 and next(blocks,None)is None,'budget')
                        check(opened==int(campaign['enabled']) and switches==int(campaign['swaps']),'gate events')
                        ranked=sorted(selected,key=lambda i:(-first[i],i))[:2]
                        check(row['nominees']==ranked,'lock')
                        best=max(truth[selected])
                        paired[arm].append(best)
                        for field,true_value in [('best',best),('regret',truth.max()-best),
                              ('named_regret',truth.max()-truth[ranked[0]]),('best_first',max(first[selected])),
                              ('nominee_repeat',lib['repeat'][ranked[0]]),('best_repeat',max(lib['repeat'][ranked]))]:
                            check(abs(float(campaign[field])-true_value)<1e-10,'endpoint '+field)
            draws=bootstrap.integers(0,size,size=(10000,size))
            for key,values in data[name]['pairs'].items():
                left,right=key.split('-')
                v=np.asarray(paired[left])-np.asarray(paired[right])
                avg=v.reshape(size,2).mean(1)
                bounds=np.percentile(avg[draws].mean(1),[.5,2.5,97.5,99.5])
                check(np.allclose(values['bounds'],bounds,rtol=0,atol=1e-10) and
                      abs(v.mean()-values['mean'])<1e-10,'library intervals')
                check(values['loss_ge1']==sum(v<=-1)and values['gain_ge1']==sum(v>=1),'harm')
        check(next(stream,None)is None and next(records,None)is None,'extra runs')
    print(n,len(scores),'paired histories verified',config)
    return custody['attempts']


def verify():
    seen=set()
    models=[]
    check(sum(replay(n,seen,models) for n in range(1,6))==153600 and len(seen)==600,'experiment cap')


if __name__=='__main__':
    verify()
