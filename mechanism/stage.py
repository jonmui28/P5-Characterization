"""Register the offline job, then generate and stage only the synthetic fixture."""
import json
import sys
from pathlib import Path
from hashlib import sha256
import shutil
import subprocess
import numpy as np
from generate import MAPS

M=Path(__file__).resolve().parent
P=M.parent
D=P/'.local'/'maps'
workers=[M/'worker.py',P/'experiment.py',P/'scale/account.py',P/'scale/composition-price.json']
pins=workers+[M/'brief.json',M/'generate.py',M/'stage.py',P/'roles.lock.json',
              *sorted((P/'records').glob('maps-*.json'))]


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path,obj):
    data=(json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError('Manifest changed: '+path.name)
    else:
        path.write_bytes(data)


def prepare():
    review=json.loads((P/'records/maps-review-2.json').read_bytes())['result']
    plan=json.loads((P/'records/maps-design-2.json').read_bytes())['result']
    if review['verdict']!='ready' or plan['measurement_budget']!=22400:
        raise ValueError('Independent review unresolved')
    if sha(P/'experiment.py')!=json.loads((P/'execution.json').read_bytes())['inputs']['experiment.py']:
        raise ValueError('Historical implementation changed')
    job=dict(schema_version=1,plan_id='P5MapsV1',script='worker.py',
             inputs=[f.name for f in workers[1:]]+['freeze.json','synthetic.npz'],args=[],
             outputs=['paths.json.gz']+[name+str(i)+'.bin.gz' for name in MAPS for i in range(2)])
    save(M/'registration.json',dict(kind='synthetic',job=job,source={str(p.relative_to(P).as_posix()):sha(p) for p in pins},
        scope='Researcher permits generation and continued offline replay. No physical work. Reviewed design 2.',
        numpy_generator=np.__version__,worker_environment='Locust factory Python, single core, NumPy SVD. No basis-axis ties expected. Stop for audit on a tie.',
        credits=22400,primary='J minus C, highest purchased first reading at 32, separately per map',
        bootstrap='10000 paired draws PCG64(81032), percentile limits; maps and noise fixed'))
    subprocess.run([sys.executable,'-B',str(M/'generate.py')],check=True)
    save(M/'freeze.json',dict(worker={p.name:sha(p)for p in workers},
        registration=sha(M/'registration.json'),input_sha256=sha(M/'synthetic.npz')))
    D.mkdir(parents=True,exist_ok=True)
    for f in workers+[M/'freeze.json',M/'synthetic.npz']:
        shutil.copyfile(f,D/f.name)
    save(D/'run.json',job)
    print(job['plan_id'],sha(M/'registration.json'),sha(M/'synthetic.npz'))


if __name__=='__main__':
    prepare()
