"""Offline audit of the sealed search, bootstrap and published scores."""
from pathlib import Path
import csv
import gzip
import json
import numpy as np
from generate import sha, MAPS, ARMS, check, starts, random

F=Path(__file__).resolve().parent
P=F.parent
raw=F/'sealed'


def read(path):
    return json.loads(path.read_bytes())


def rows(name):
    with (F/name).open(encoding='utf8')as file:
        return list(csv.DictReader(file))


def verify():
    custody=read(F/'custody.json')
    reg=read(F/'registration.json')
    lock=read(F/'seal.json')
    check(sha(F/'seal.json')==custody['seal'],'execution seal')
    check(sha(F/'registration.json')==lock['registration'],'protocol')
    for k,h in reg['source'].items():
        check(sha(P/k)==h,'changed input '+k)
    rescored=read(F/'rescore.json')
    check(sha(F/'rescore.json')==custody['score_sha256'],'scoring record')
    check(sha(F/'scoring.json')==rescored['earlier'] and sha(F/'orient.py')==rescored['script_sha256'],'addendum')
    for k,h in read(F/'scoring.json')['returned'].items():
        check(sha(raw/k)==h,'search output '+k)
    for k,h in custody['returned'].items():
        check(sha(F/k)==h,'score output '+k)
    for key in ('policies','contrasts'):
        check(all(read(F/'evidence.json')[name][key] for name in MAPS),'brief coverage')
    ledger={(int(r['library']),int(r['start']),r['arm']):r for r in rows('runs.csv')}
    check(len(ledger)==3600,'roster')
    paired=rows('paired.csv')
    check(len(paired)==180,'pair roster')
    stream=random(900032)
    vault=np.load(raw/'vault.npy',allow_pickle=False)
    check(vault.shape==(200,3,231),'score vector')
    count=0
    for family,label in enumerate(MAPS):
        lookup={line['contrast']:line for line in paired if line['stratum']==label}
        check(len(lookup)==36,'library contrasts')
        diff=[]
        ties=[]
        room=[]
        with gzip.open(raw/(label+'.json.gz'),'rt',encoding='utf8')as file:
            for g in range(40*family,40*(family+1)):
                truth,initial,repeat=vault[g]
                for slot in range(2):
                    best={}
                    for arm in ARMS:
                        trace=json.loads(next(file))
                        ids=[a[0] for a in trace['actions']]
                        check((trace['library'],trace['start'],trace['arm'])==(g,slot,arm),'matching')
                        check(len(set(ids))==len(ids)==32 and ids[:8]==starts(g,slot),'budget')
                        top=sorted(ids,key=lambda t:(-initial[t],t))[:2]
                        row=ledger[g,slot,arm]
                        check(top==trace['nominees']==[int(row['id1']),int(row['id2'])],'rank')
                        best[arm]=max(truth[ids])
                        for field,value in [('best',best[arm]),('first',max(initial[ids])),
                                ('identified',max(truth)-truth[top[0]]),('repeat1',repeat[top[0]]),
                                ('second',max(repeat[top])),('regret',max(truth)-best[arm])]:
                            check(float(row[field])==value,'endpoint '+field)
                        count+=len(ids)
                    d=best['J']-best['C']
                    diff.append(d)
                    if d==0:
                        ties.append((max(truth)==best['J'],max(truth[ids[:8]])==max(truth)))
                        room.append(max(truth)-best['J'])
            check(next(file,None)is None,'extra trajectories')
        effects=np.array(diff)
        means=effects.reshape(40,2).mean(axis=1)
        boot=means[stream.integers(0,40,size=(10000,40))].mean(axis=1)
        primary=lookup['J-C']
        for key,value in zip(('lower99','best_low','best_high','upper99'),np.percentile(boot,[.5,2.5,97.5,99.5])):
            check(np.isclose(float(primary[key]),value,atol=1e-12,rtol=0),'bootstrap')
        for key,value in dict(wins=sum(effects>0),ties=len(ties),losses=sum(effects<0),
                              both_hit=sum(hit for hit,_ in ties),starting_hit=sum(x for _,x in ties),
                              tie_room=sum(v>1 for v in room),harm=sum(effects<=-1),gain=sum(effects>=1)).items():
            check(int(primary[key])==value,'headroom '+key)
        check(np.isclose(float(primary['best']),means.mean()),'primary')
        print(label,'positive / flat / negative libraries',sum(means>0),sum(means==0),sum(means<0))
    check(count==115200,'study budget')
    print('Verified 3600 histories, sealed nominees and returns, library-level intervals and tie partitions.')


if __name__=='__main__':
    verify()