"""Freeze a separately allocated, pre-reviewed synthetic study. No draws here."""
from pathlib import Path
import json
import shutil
from generate import MAPS,ARMS,LIBRARIES,STARTS,TOTAL,BUDGET,check,sha

F=Path(__file__).resolve().parent
P=F.parent
D=P/'.local'/'replication'
read=lambda p:json.loads(p.read_bytes())


def once(path,obj):
    data=(json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
    if path.exists():
        check(path.read_bytes()==data,'plan changed '+path.name)
    else:
        path.write_bytes(data)


def prepare():
    record=P/'records'
    decisions=sorted(record.glob('amend-review-*.json'))
    check(len(decisions)==1 and read(decisions[-1])['result']['verdict']=='ready','unresolved')
    check(read(record/'amend-design-1.json')['result']['measurement_budget']==TOTAL==115200,'grant')
    check((LIBRARIES,STARTS,len(ARMS),BUDGET)==(40,2,9,32),'shape')
    scripts=[F/'worker.py',F/'generate.py',P/'experiment.py',P/'scale/account.py',P/'scale/composition-price.json']
    historical=read(P/'mechanism/registration.json')['source']
    for p in scripts[2:]:
        check(sha(p)==historical[p.relative_to(P).as_posix()],'historical source')
    sources=scripts+[F/'stage.py',F/'score.py',F/'brief.json',F/'precedent.json',
        P/'roles.lock.json',P/'replication_stage.py',P/'mechanism/report.py',
        *sorted(record.glob('fresh-*.json')),*sorted(record.glob('amend-*.json'))]
    job=dict(schema_version=1,plan_id='P5FreshV1',script='worker.py',
             inputs=[p.name for p in scripts[1:]]+['seal.json'],args=[],
             outputs=[s+'.json.gz' for s in MAPS]+['vault.npy','libraries.json'])
    manifest=dict(kind='synthetic',source={p.relative_to(P).as_posix():sha(p) for p in sources},
        authority='User requested the recommended study with new simulated libraries, all 32 purchases and additional variance controls. Synthetic execution grant only. Independent approval in amend-review-1.',
        environment='Single-core Locust worker. PCG64 per library and slot in generator order. No replacement libraries.',
        primary='Highest purchased latent conductivity J minus C on each map family. No pooling. Library bootstrap, PCG64(900032).',
        rank='Historical experiment.py with mechanism/report.py. All 32 finite sites eligible. Sort descending by first read then ascending ID. Freeze two IDs. Historical repeat is their higher repeat. Report rank-one confirmation separately.',
        release='All eight non-C arms after eight starts then adaptive pairs. Shift slot 1000+2g+r. One composition per attempt. No incremental attempt for a paid characterization or repeat.',
        fit='SVD rank and basis orientation checked on starting data. Stop if top axes are unresolved, missing or tied. Standardize only the released starts. Match scalar posterior moments and independent boundary bonus on the same fitted history.',
        exposure='Only purchased truth-free first readings and released features flow to the search. Audit all traces before scoring. Withhold findings on any failed check.',
        libraries=200,arms=list(ARMS),starts_per_library=STARTS,attempts=TOTAL,job=job)
    once(F/'registration.json',manifest)
    once(F/'seal.json',dict(registration=sha(F/'registration.json'),scripts={p.name:sha(p) for p in scripts}))
    D.mkdir(exist_ok=True,parents=True)
    for p in scripts+[F/'seal.json']:
        shutil.copyfile(p,D/p.name)
    once(D/'run.json',job)
    print(job['plan_id'],sha(F/'registration.json'),sha(F/'seal.json'))


if __name__=='__main__':
    prepare()
