"""Audit the public synthetic study without the factory, network, or private inputs."""
from pathlib import Path
import csv
import gzip
import itertools
import json
import numpy as np
from generate import make, sha, MAPS

M=Path(__file__).resolve().parent
P=M.parent


def read(name):
    return json.loads((M/name).read_bytes())


def rows(name):
    with (M/name).open(encoding='utf8')as f:
        return list(csv.DictReader(f))


def check(ok,label):
    if not ok:
        raise ValueError(label)


def verify():
    reg=read('registration.json')
    lock=read('freeze.json')
    meta=read('audit.json')
    check(all(sha(P/k)==h for k,h in reg['source'].items()),'changed design')
    check(sha(M/'registration.json')==lock['registration'],'changed registration')
    check(sha(M/'synthetic.npz')==lock['input_sha256'],'changed data')
    check(sha(M/'paths.json.gz')==meta['outputs']['paths.json.gz'],'changed histories')
    data=make()
    with np.load(M/'synthetic.npz',allow_pickle=False)as vault:
        for k,v in data.items():
            if v.dtype.kind=='f':
                check(np.allclose(vault[k],v,atol=1e-12,rtol=0),k)
            else:
                check(np.array_equal(vault[k],v),k)
    paths=json.loads(gzip.decompress((M/'paths.json.gz').read_bytes()))
    arms=[r['arm']for r in paths[:7]]
    check(len(set(arms))==7 and len(paths)==700,'arms')
    metrics=rows('histories.csv')
    check(len(metrics)==700,'summaries')
    scores={}
    for j,lib in enumerate(MAPS):
        for slot in range(1,21):
            start=np.random.Generator(np.random.PCG64(51000+slot)).choice(231,8,replace=False).tolist()
            for i,arm in enumerate(arms):
                number=j*140+(slot-1)*7+i
                run=paths[number]
                log=run['actions']
                row=metrics[number]
                check((run['library'],run['arm'],run['start'])==(lib,arm,slot),'pairing')
                check((row['library'],row['arm'],int(row['start']))==(lib,arm,slot),'summary key')
                ids=[x['site']for x in log]
                check(ids[:8]==start and len(ids)==len(set(ids))==run['spent']==32,'budget')
                check(all(0<=x<231 for x in ids),'id')
                for t,a in enumerate(log):
                    check(a['credits']==t+1,'attempt price')
                    if t>=8:
                        expected=sorted(ids[:t-t%2])if i else []
                        check(a['profile_ids']==expected,'premature profile')
                        for key in ('plain','no_bonus','no_cov','zero_base'):
                            if key in a:
                                check(0<=a[key]<231 and a[key]not in ids[:t],'eligibility')
                check(len(run['blocks'])==(13 if i else 0),'release count')
                for b,(paid,valid,donors)in enumerate(run['blocks']):
                    batch=sorted(ids[:8] if b==0 else ids[6+b*2:8+b*2])
                    check(batch==paid==valid==sorted(donors),'donors')
                    check(all((x!=y)==(i>=4) for x,y in zip(batch,donors)),'linkage')
                first=data['initial'][j]
                top=sorted(ids,key=lambda k:(-first[k],k))[:2]
                check(top==run['nominees'],'repeat lock')
                for endpoint,value in [('first',max(first[ids])),('second',max(data['repeat'][j,top]))]:
                    check(abs(float(row[endpoint])-value)<1e-12,'measurement')
                    scores.setdefault((lib,endpoint,arm),[]).append(value)
    contrasts=rows('pairs.csv')
    check(len(contrasts)==250,'contrast count')
    draws=np.random.Generator(np.random.PCG64(81032)).integers(0,20,size=(10000,20))
    estimates={}
    for lib,endpoint in itertools.product(MAPS,('first','second')):
        u={a:np.array(scores[lib,endpoint,a])for a in arms}
        diff={b+'-'+a:u[b]-u[a] for a,b in itertools.combinations(arms,2)}
        diff.update({a+'-'+b:u[a]-u[b]for a,b in zip(arms[1:4],arms[4:])})
        diff['interaction']=u[arms[3]]-u[arms[1]]-u[arms[2]]+u['C']
        for name,x in diff.items():
            estimates[lib,endpoint,name]=x
    for row in contrasts+rows('effects.csv'):
        key=(row['endpoint'],row['contrast'])
        if 'library'in row:
            x=estimates[row['library'],*key]
        else:
            x=estimates[row['positive'],*key]-estimates[row['negative'],*key]
        check(np.allclose(x,[float(row['slot'+str(i)])for i in range(1,21)],rtol=0,atol=1e-12),'slot')
        bounds=np.percentile(x[draws].mean(axis=1),[2.5,97.5])
        check(np.allclose([x.mean(),*bounds],[float(row[k])for k in ('mean','low','high')],atol=1e-11),'interval')
        check([sum(x>0),sum(x==0),sum(x<0)]==[int(row[k])for k in ('wins','ties','losses')],'signs')
    print('Synthetic records verified: 700 runs, 22400 purchases, 250 contrasts and 16 paired mechanism tests.')


if __name__=='__main__':
    verify()
