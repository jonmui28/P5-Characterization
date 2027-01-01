"""Prepare a reviewed gate trial, acquire its sealed output, then open the next handoff."""
from pathlib import Path
from hashlib import sha256
import csv
import json
import re
import shutil
import sys
from generate import check,sha,MAPS

D=Path(__file__).resolve().parent
P=D.parent
ARCHIVE=P/'records'
STAGE=P/'.local'/'gates'


def read(p):
    return json.loads(p.read_bytes())


def pin(p,data):
    blob=(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf8')
    if p.exists():
        check(blob==p.read_bytes(),'would change '+str(p.name))
    else:
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_bytes(blob)


def record(tag):
    return read(ARCHIVE/(tag+'.json'))['result']


def accepted(prefix,design):
    tags=sorted(ARCHIVE.glob(prefix+'-review-*.json'))
    check(1<=len(tags)<=3,'round count')
    for i in range(1,len(tags)+1):
        value=record(prefix+'-'+design+'-'+str(i))
        review=record(prefix+'-review-'+str(i))
        check(review['verdict']in ('ready','approved','accept') if i==len(tags)else review['verdict']=='revise','open '+prefix)
    return value


def decode(n):
    proposal=accepted('gate'+str(n),'design')
    limits=51200 if n==5 else 25600
    check(proposal['measurement_budget']==limits,'budget')
    choices=[]
    for line in proposal['controls']:
        match=re.fullmatch(r'PICK model=([JS]) loss=(MAE|MSE) warm=(4|6|8) margin=(0(?:\.0+)?|0?\.05|0?\.10?|0?\.20?) window=(all|6|8|12)',line.strip())
        if match:
            model,loss,warm,margin,window=match.groups()
            choices.append(dict(model=model,loss=loss,warm=int(warm),margin=float(margin),window=window))
    check(len(choices)==1,'single executable PICK')
    selected=choices[0]
    check(selected['window']=='all'or int(selected['window'])>=selected['warm'],'short memory')
    earlier=[read(D/str(i)/'seal.json')['selection']for i in range(1,n)]
    check((selected in earlier)==(n==5),'discovery / confirmation constraint')
    return selected


def scripts():
    return [D/'worker.py',P/'replication/generate.py',P/'experiment.py',P/'scale/account.py',P/'scale/composition-price.json']


def protocol():
    return [D/'brief.json',D/'stage.py',P/'gates_stage.py',P/'roles.lock.json',*scripts()]


def setup(n):
    check(n in range(1,6),'invalid round')
    folder=D/str(n)
    allocation=read(D/'campaign.json')
    files=protocol()
    for file in files:
        check(sha(file)==allocation['files'][file.relative_to(P).as_posix()],'frozen '+file.name)
    past=[]
    for i in range(1,n):
        check(accepted('learn'+str(i),'analysis') is not None,'missing review')
        past.extend((D/str(i)/s for s in ('seal.json','receipt.json','evidence.json')))
    path=STAGE/str(n)
    path.mkdir(parents=True,exist_ok=True)
    files=scripts()
    job=dict(schema_version=1,plan_id='P5GatesR'+str(n),script='worker.py',
        inputs=[p.name for p in files[1:]]+['seal.json'],args=[],
        outputs=['purchases.json.gz','summary.json','runs.csv'])
    calls=[*sorted(ARCHIVE.glob(f'gate{n}-*.json')),ARCHIVE/'gates-intake.json',
           *sorted(ARCHIVE.glob('learn*-*.json')),folder/'history.json',D/'campaign.json',*past]
    pin(folder/'seal.json',dict(kind='synthetic',round=n,attempts=51200 if n==5 else 25600,
        selection=decode(n),job=job,scripts={p.name:sha(p)for p in files},
        protocol={p.relative_to(P).as_posix():sha(p)for p in calls}))
    for source in files+[folder/'seal.json']:
        target=path/source.name
        check(not target.exists() or sha(target)==sha(source),'changed stage')
        if not target.exists():
            shutil.copyfile(source,target)
    pin(path/'run.json',job)
    print('locked',n,decode(n),sha(folder/'seal.json'),flush=True)
    return path/'run.json'


def collect(n):
    h=D/str(n)
    path=STAGE/str(n)
    seal=read(h/'seal.json')
    output,=path.glob('locust-*')
    receipt=read(output/'_receipt.json')
    files={name:sha(output/name)for name in seal['job']['outputs']}
    check(files==receipt['outputs'],'worker outputs')
    summary=read(output/'summary.json')
    custody=summary['custody']
    check(custody['seal']==sha(h/'seal.json')==sha(path/'seal.json'),'job identity')
    check(custody['attempts']==seal['attempts'] and summary['selection']==seal['selection'],'study')
    check(custody['traces']==files['purchases.json.gz'] and custody['scores']==files['runs.csv'],'handoff')
    for name,hashcode in files.items():
        p=h/name
        check(not p.exists()or sha(p)==hashcode,'evidence changed')
        if not p.exists():
            shutil.copyfile(output/name,p)
    pin(h/'receipt.json',dict(kind='synthetic',backend='Locust',slurm_job_id=receipt['slurm_job_id'],
        python=receipt['python'],outputs=files,seal=custody['seal']))
    # Share prespecified contrasts, not purchase histories, job metadata or hidden arrays.
    packet={k:v for k,v in summary.items() if k!='custody'}
    packet['custody']={k:v for k,v in custody.items() if k not in ('traces','scores','seal')}
    packet['prior']=read(h/'history.json')
    packet['prospective']=accepted('gate'+str(n),'design')
    for key in MAPS:
        metrics=packet[key]
        metrics['pairs']={k:v for k,v in metrics['pairs'].items()if k in ('G-C','G-D','G-U','U-C','D-C')}
    pin(h/'evidence.json',packet)
    print('scored',n,receipt['slurm_job_id'],custody['campaigns'],custody['attempts'])
    for key in MAPS:
        comp=summary[key]['pairs']['G-C']
        print(key,round(comp['mean'],4),[round(z,3)for z in comp['bounds'][1:3]],
              comp['wins'],comp['ties'],comp['losses'],comp['loss_ge1'])


def handoff(n):
    latest=accepted('learn'+str(n),'analysis')
    check(n<5,'no sixth trial')
    trail=[]
    for i in range(1,n+1):
        row=read(D/str(i)/'summary.json')
        analysis=accepted('learn'+str(i),'analysis')
        trail.append(dict(id=i,choice=row['selection'],conclusion=analysis['scientific_conclusion'],
            families={k:[round(row[k]['pairs']['G-C']['mean'],5),row[k]['pairs']['G-C']['loss_ge1'],
                         round(row[k]['pairs']['G-D']['mean'],5),round(row[k]['arms']['G']['swaps'],3)] for k in MAPS}))
    next_round=n+1
    packet=dict(round=next_round,remaining_including_current=5-n,previous=trail,
        columns='G-C primary; #loss >=1 vs C; G-D linkage; mean changed choices relative to own C per 24.',
        advice=latest['uncertainties'][:2],
        mandate='Select one EXACT previously run configuration, no edits. Name source round, rationale, harm and frozen predictions. Test once on independent held-out libraries. This is the one confirmation.' if n==4 else 'Design one unused configuration in light of this reviewed history. Explain which failure it probes, and why changing the proposed parameter is informative.')
    pin(D/str(next_round)/'history.json',packet)
    print('Evidence handed to next designer',next_round,flush=True)
