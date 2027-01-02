"""Register and stage the approved P5 archival replay, or fail closed on any change."""
import json
import hashlib
import re
import shutil
from pathlib import Path

L=Path(__file__).resolve().parent
P=L.parent
RAW=P/'.local'/'measured'
EXEC=RAW/'execution'
REC=P/'records'


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(ok,why):
    if not ok:
        raise ValueError(why)


def pin(path,data):
    payload=(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
    if path.exists():
        check(path.read_bytes()==payload,path.name)
    else:
        path.write_bytes(payload)


def setup():
    old=read(P/'gated/campaign.json')['files']
    for name,h in old.items():
        check(sha(P/name)==h,name)
    catalog=read(L/'catalog.json')
    check(catalog['loader']==sha(L/'ingest.py') and catalog['audit']==sha(P/'library-screen/inventory.json')
          and catalog['baseline']==sha(P/'experiment.py'),'archive manifest')
    for file,h in read(L/'custody.json')['reconciliation']['frozen_sources'].items():
        check(sha(P/file.replace(chr(92),'/'))==h,file)
    for prefix,passcode in [('archive4','ready'),('elig4','accept')]:
        check(read(REC/(prefix+'-review-1.json'))['result']['verdict']==passcode,prefix)
    findings=read(REC/'elig4-analysis-1.json')['result']['findings']
    claims=[q['claim']for q in findings if q['claim'].startswith(('ELIGIBLE ','HOLD '))]
    check(len(claims)==4 and len(set(claims))==4,'individual disposition')
    admitted=[]
    blocked=[]
    for i,q in enumerate(catalog['inputs']):
        check(i==q['index'] and q['license']=='cc-by-4.0' and not q['action_mask_public'],'input')
        if 'HOLD '+q['key'] in claims:
            blocked.append(q['key'])
            continue
        check('ELIGIBLE '+q['key'] in claims and i in (0,3),'scope')
        check(q['sites_retained']==q['profile_count'] and q['shared_sets']==20,'coverage')
        check(q['job_file']=='library%d.npz'%i and sha(RAW/q['job_file'])==q['job_sha256'],'payload')
        admitted.append(q)
    check([q['index']for q in admitted]==[0,3] and len(blocked)==2,'closed grant')
    sources=[P/'experiment.py',P/'scale/account.py',P/'scale/composition-price.json']
    sources.extend(RAW/q['job_file'] for q in admitted)
    files={q.name:sha(q)for q in sources}
    instructions=[P/n for n in ('RULES.md','AGENTS.md','measured_stage.py','plan.py',
        'records/amend-design-1.json','records/amend-review-1.json','library-screen/coverage.py')]
    instructions.extend(L/n for n in ('brief.json','catalog.json','ingest.py','custody.json','worker.py','lock.py'))
    instructions.extend(sorted(REC.glob('archive4-*.json')))
    instructions.extend(sorted(REC.glob('elig4-*.json')))
    record={q.relative_to(P).as_posix():sha(q)for q in instructions}
    lock=dict(executor='v3 factory Locust Python operator, public archives only',frames=admitted,held=blocked,
        attempts=5120*len(admitted),held_unused=5120*len(blocked),files=files,baseline=old,protocol=record,
        rules='archive4-design-1 and eligibility limits. No prospective measurements, transfers, confirmations or later substitution.',
        reconciliation='Use prior campaign kernel, ranking, preprocessing, aligned and deranged acquisition and release. Only administrative budget 32, repeats 0. Eight starts, then releases in pairs. G uses S after six paired prior valid forecasts if shared MAE is strictly smaller. No target masks or cross-frame updates.',
        review='v3 locked intake, designer, plan reviewer, separate evidence analyst, results reviewer. Historical search over site slots. No new model fitting outside paid observations.',
        environment='Prior v3 Locust Python profile, NumPy PCG64, Python assertions required. Record resolved worker runtime on return.',
        delivery='Hosted MLflow per archive and public P5 repository. Earlier synthetic accounts are closed.')
    pin(L/'lock.json',lock)
    EXEC.mkdir(parents=True,exist_ok=True)
    sources.extend([L/'worker.py',L/'lock.json'])
    for p in sources:
        dest=EXEC/p.name
        if not dest.exists():
            shutil.copyfile(p,dest)
        check(sha(dest)==sha(p),p.name)
    script=(L/'worker.py').read_text()
    outputs=re.findall(r"ROOT/'([^']+\.(?:json.gz|csv|json))'",script)
    outputs=list(dict.fromkeys(q for q in outputs if q!='lock.json'))
    check(len(outputs)==3,'outputs')
    job=dict(schema_version=1,plan_id='P5MeasuredV1',script='worker.py',args=[],
             inputs=[p.name for p in sources if p.name!='worker.py'],outputs=outputs)
    pin(L/'registration.json',dict(job=job,scripts={p.name:sha(p)for p in sources},attempts=lock['attempts']))
    pin(EXEC/'run.json',job)
    return EXEC/'run.json'


if __name__=='__main__':
    print('sealed',setup().name)
