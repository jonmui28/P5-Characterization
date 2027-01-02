"""Public archive gate, exact historical alignment and registered transfer settings."""
from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parent.parent
D=P/'handoff'
R=P/'records'
EXEC=P/'.local'/'handoff'/'execution'
read=lambda p:json.loads(p.read_bytes())


def pin(path,info):
    raw=(json.dumps(info,indent=2,allow_nan=False,ensure_ascii=False)+'\n').encode()
    if path.exists():
        assert path.read_bytes()==raw,path
    else:
        path.write_bytes(raw)


import csv,gzip,numpy as np
from collections import defaultdict
L=P/'measured'
meta=read(L/'lock.json')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def validate():
  for f,b in (meta['baseline']|meta['protocol']).items():assert sha(P/f)==b,f
  for f,b in read(L/'receipt.json')['outputs'].items():assert sha(L/f)==b
  hist={}
  with gzip.open(L/'purchases.json.gz','rt')as z:
    for line in z:
        q=json.loads(line)
        if q['arm']in ('C','B','J'):hist[q['slot'],q['arm']]=[i['site']for i in q['history']]
  scores={(int(x['slot']),x['arm']):x for x in csv.DictReader((L/'trajectories.csv').open())}
  assert len(hist)==120 and len(scores)==320
  for frame in meta['frames']:
    j=frame['index']
    z=P/'.local'/'measured'/frame['job_file']
    assert sha(z)==frame['job_sha256']
    with np.load(z,allow_pickle=False) as data:
        for k,h in frame['array_sha256'].items():assert hashlib.sha256(data[k].tobytes()).hexdigest()==h
        n=len(data['ids'])
        for i in range(1,21):
            slot=10000+100*j+i
            initial=np.random.Generator(np.random.PCG64(51000+slot)).choice(n,8,replace=False).tolist()
            for arm in ('C','B','J'):
                action=hist[slot,arm]
                assert len(set(action))==len(action)==32 and action[:8]==initial
                old=scores[slot,arm]
                assert old['library']==frame['key']and float(old['best'])==float(np.nanmax(data['value'][action]))
  return hist,scores

def accepted(prefix,verdict):
    record=sorted(R.glob(prefix+'-review-*.json'))[-1]
    assert read(record)['result']['verdict']==verdict
    return record.name.split('-')[-1]


def stage():
    assert __debug__
    design=accepted('hplan','ready')
    assert read(R/('hplan-design-'+design))['result']['measurement_budget']==1280
    predecessor=P/'cameo'
    prior=read(predecessor/'lock.json')
    for name,h in prior['protocol'].items():
        assert sha(P/name)==h
    for name,h in read(predecessor/'receipt.json')['outputs'].items():
        assert sha(predecessor/name)==h
    assert read(D/'reference.json')['candidate']==sha(D/'worker.py')
    assert read(D/'reference.json')['original']==sha(predecessor/'worker.py')
    check=accepted('clift','accept')
    analysis=read(R/('clift-analysis-'+check))['result']['findings']
    assert all(any(t['claim']=='CLEAR '+frame['key'] for t in analysis)for frame in meta['frames'])
    assert [t['index']for t in meta['frames']]==[0,3]
    validate()
    sources=[P/'scale/account.py',P/'scale/composition-price.json']
    sources.extend(P/'.local'/'measured'/q['job_file']for q in meta['frames'])
    receipts=list(R.glob('cmap-*.json'))+list(R.glob('ccheck-*.json'))
    receipts.extend(R.glob('clift-*.json'))
    receipts.extend(R.glob('hplan-*.json'))
    receipts.extend([D/'worker.py',D/'stage.py',D/'brief.json',D/'reference.json',P/'handoff_stage.py',P/'roles.lock.json'])
    receipts.extend(predecessor/f for f in ('lock.json','report.json','paths.json','receipt.json','comparison.csv','checks.json','transfer.md','worker.py'))
    receipts.extend(L/f for f in ('trajectories.csv','purchases.json.gz','receipt.json','lock.json','custody.json'))
    protocol={p.relative_to(P).as_posix():sha(p)for p in sorted(receipts)}
    lock=dict(protocol=protocol,files={p.name:sha(p)for p in sources},frames=meta['frames'],
        attempts=1280,executor='v3 Locust retrospective search, public data only',held=meta['held'],
        primary='Scaled minus C per family. Best first eligible score at 32 paid. 20 pairs. Keep J-C historical. No transfers.',
        comparison='Historical C B J and earlier scaled transfer frozen. No old allocation reused. Same 20 starts per library, normalize on eight only, 24 additional actions each. Hold BO once triggered, clock successful region GP queries only.',
        roles='Separate design, plan review, custody, custody review, numerical operator, results analyst and results review.',
        delivery='Public GitHub P5 archive and permanent hosted MLflow aggregates.')
    pin(D/'lock.json',lock)
    sources.extend([D/'worker.py',D/'lock.json'])
    EXEC.mkdir(exist_ok=True,parents=True)
    for p in sources:
        target=EXEC/p.name
        if not target.exists():
            shutil.copyfile(p,target)
        assert sha(target)==sha(p)
    job=dict(schema_version=1,plan_id='P5HandoffV1',script='worker.py',args=[],
             inputs=[p.name for p in sources if p.name!='worker.py'],outputs=['paths.json','status.json'])
    pin(D/'registration.json',dict(job=job,scripts={p.name:sha(p)for p in sources}))
    pin(EXEC/'run.json',job)
    return EXEC/'run.json'


if __name__=='__main__':
    print(stage().name)
