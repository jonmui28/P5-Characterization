"""Independent public checks on the campaign summaries, selection and score contrasts."""
from pathlib import Path
import csv
import json
from collections import Counter
import itertools
from hashlib import sha256
from math import isclose
from statistics import mean,median

root=Path(__file__).resolve().parent
art=root/'outcomes'


def read(file):
    return json.loads(file.read_bytes())


def data(name):
    with (art/name).open('r',encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))


def check(obj,tag):
    if not obj:
        raise ValueError(tag)


def verify():
    audit=read(art/'custody.json')
    record=read(root/'execution.json')
    for name,stamp in record['protocol'].items():
        check(sha256((root/name).read_bytes()).hexdigest()==stamp,name)
    source=read(root/'screening.json')
    chosen=['HTEM'+str(i) for i in source['masked_shortlist']]
    check(len(chosen)==2 and sorted(record['snapshot'])==chosen,'cohort')
    check(all(z['n']==44 and z['channels']==661 and z['verified_repeats']==0
              for z in record['snapshot'].values()),'library facts')
    starts=data('starts.csv')
    out=data('paired.csv')
    arms=['C','B','S','J','B_shift','S_shift','J_shift']
    prices=['bundle','extra']
    paid=credits=idle=adaptive=0
    roster={}
    for row in starts:
        name,rate,arm,k=row['library'],row['price'],row['arm'],int(row['start'])
        p=2 if rate=='extra' and arm!='C' else 1
        n=int(row['count'])
        check(n*p==int(row['queries'])==28 and int(row['reserved'])==2 and
              n==8+int(row['adaptive']),'counts')
        check(float(row['initial_best'])<=float(row['maximum']),'initial')
        paid+=n
        credits+=n*p
        idle+=int(row['reserved'])
        adaptive+=n-8
        roster[name,rate,k,arm]=row
    check(len(starts)==len(roster)==audit['trajectories']==560,'trajectory count')
    check((paid,credits,idle,adaptive)==(12320,15680,1120,7840),'ledger')
    check(len(out)==84,'contrast count')
    for name,rate in itertools.product(chosen,prices):
        for slot in range(1,21):
            rows=[roster[name,rate,slot,arm] for arm in arms]
            check(len(set(x['initial_best'] for x in rows))==1,'mismatched starts')
        for right,left in itertools.combinations(arms,2):
            d,=[r for r in out if r['difference']==left+'-'+right and
                (name,rate)==(r['library'],r['price'])]
            gaps=[float(roster[name,rate,i,left]['maximum'])-float(roster[name,rate,i,right]['maximum'])
                  for i in range(1,21)]
            check(int(d['n'])==20 and isclose(mean(gaps),float(d['average']),abs_tol=1e-14)
                  and isclose(median(gaps),float(d['median']),abs_tol=1e-14),'paired means')
            check([sum(q>0 for q in gaps),sum(q==0 for q in gaps),sum(q<0 for q in gaps)]==
                   [int(d[t])for t in ('wins','ties','losses')],'paired counts')
    check(len(data('extra-minus-bundle.csv'))==14,'price effects')
    check(sum(int(a['decisions'])for a in data('mechanisms.csv'))==4160,'shared tests')
    print('Two libraries, 560 trajectories, 84 contrasts, 30 credits per arm. No confirmed repeat endpoint.')


if __name__=='__main__':
    verify()
