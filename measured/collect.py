"""Verify the sealed replay and prepare the aggregate v3 results packet."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
from lock import P,L,EXEC,check,pin,sha,read


def traces(folder,lock,summary):
    # Offline auditor only. No policy decisions, new measurements or fitting.
    sys.path.insert(0,str(EXEC if EXEC.exists() else P/'scale'))
    sys.path.insert(1,str(P))
    import worker as w
    with gzip.open(folder/'purchases.json.gz','rt')as fp:
        paths=[json.loads(line)for line in fp]
    with (folder/'trajectories.csv').open(newline='')as fp:
        rows={(int(x['slot']),x['arm']):x for x in csv.DictReader(fp)}
    check(len(rows)==len(paths)==320,'complete logs')
    diagnostics={}
    for item in lock['frames']:
        lib=item['key']
        p=EXEC/item['job_file']
        check(sha(p)==item['job_sha256'],'data hash')
        with np.load(p,allow_pickle=False) as files:
            data={k:files[k] for k in files.files}
        valid=np.isfinite(data['value'])
        check(all(__import__('hashlib').sha256(data[k].tobytes()).hexdigest()==h
                  for k,h in item['array_sha256'].items()),'published arrays')
        if item['index']==0:
            check(np.array_equal(data['record'],data['raw'][:,0]),'first archived reading')
            check(np.array_equal(valid,data['record']>0),'censoring')
            check(np.allclose(-np.log(data['record'][valid]),data['value'][valid]),'probe direction')
        else:
            check(np.allclose(-data['record'],data['value'],equal_nan=True),'activity direction')
        trials={}
        switches=[]
        status=[]
        for entry in paths:
            if entry['library']!=lib:
                continue
            slot,arm=entry['slot'],entry['arm']
            sites,_=w.audit(entry,data)
            row=rows[slot,arm]
            check(entry['index']==item['index'] and slot==10000+100*item['index']+entry['start'],'paired slot')
            check(row['library']==lib and int(row['attempts'])==32,'library')
            check(int(row['failed'])==int((~valid[sites]).sum()),'charged misses')
            check(np.isclose(float(row['best']),np.nanmax(data['value'][sites])),'best score')
            check(np.isclose(float(row['native']),data['record'][entry['nominees'][0]]),'native units')
            check(int(row['registered_site'])==int(data['ids'][entry['nominees'][0]]),'roster identity')
            trials[slot,arm]=entry
            if arm=='G':
                online=[e['action']['enabled']for e in entry['history'][8:]]
                switches.append(sum(i!=j for i,j in zip(online,online[1:])))
                status.append(sum(online))
        check(len(trials)==160 and len(status)==20,'balanced')
        rollup=summary['comparisons'][lib]
        rescored=w.score(data,trials,lib,item['index'])
        for row in rescored:
            row.update(roster=len(valid),valid_labels=int(valid.sum()))
        effects=w.describe(rescored,lib,item['index'])
        for k,z in effects['comparisons'].items():
            check(z==rollup['comparisons'][k],k)
        check(effects['arms']==rollup['arms'],'independent replay')
        diagnostics[lib]=dict(gate_switches_by_start=switches,shared_enabled_by_start=status,
            starts_with_switch=sum(n>0 for n in switches),shared_selected=sum(status),
            started_at_ceiling=sum(float(row['initial'])==float(row['observed_ceiling'])for row in rows.values()
                                   if row['library']==lib and row['arm']=='C'),
            checks='All starts, score orientation, valid sites, originals, nominees, costs, permissions, donors, forecast timing, choices, bootstrap and aggregates reconciled.')
    return diagnostics


def collect():
    from lock import setup
    path=setup()
    out,=path.parent.glob('locust-*')
    record=read(out/'_receipt.json')
    reg=read(L/'registration.json')
    files={k:sha(out/k)for k in reg['job']['outputs']}
    check(files==record['outputs'],'readback')
    summary,=[k for k in files if k.endswith('.json')]
    data=read(out/summary)
    info=data['custody']
    check(info['inputs']==sha(L/'lock.json') and info['attempts']==reg['attempts']==10240,'identity')
    check(info['traces']==files['purchases.json.gz'] and info['first']==files['trajectories.csv'],'ledgers')
    lock=read(L/'lock.json')
    audit=traces(out,lock,data)
    for name in files:
        if not (L/name).exists():
            (L/name).write_bytes((out/name).read_bytes())
        check(sha(L/name)==files[name],'copy')
    pin(L/'receipt.json',dict(backend='Locust',slurm_job_id=record['slurm_job_id'],
        python=record['python'],outputs=files,seal=info['inputs'],audit=audit))
    primary=['J-C','B-C','S-C','G-C','J-S','J-B','S-B','B-B_shift','S-S_shift','J-J_shift','G-S']
    bundle={}
    for key,q in data['comparisons'].items():
        keep={k:v for k,v in q['comparisons'].items()if k in primary or
              any(k==b+'-'+a for a,b in (t.split('-')for t in primary))}
        check(len(keep)==len(primary),'planned contrasts')
        bundle[key]=dict(scope=lock['frames'][int(q['index']==3)]['identity'],counts=q['counts'],
            arms=q['arms'],comparisons=keep,audit=audit[key])
    pin(L/'evidence.json',dict(prospective=read(P/'records/archive4-design-1.json')['result'],
        disposition=read(P/'records/elig4-analysis-1.json')['result'],
        evidence=dict(custody=info,measured=bundle,held=lock['held'],
            limits='Only two archival joins. Same release sampled at 20 paired starts. Empirical ceiling on available labels. No confirmation. Higher scores preferred: oxide minus ln first positive-required R (nonpositive first row charged failure, never skip forward). Median column rescored on same purchases. HER negative of published signed aggregate. Shifts permute within paid blocks. Repeated starts never independent materials. No study extension.')))
    print('verified',info['attempts'],len(files))


if __name__=='__main__':
    collect()
