"""Custodian release check before search. No properties leave this process except in locked.npz."""
from pathlib import Path
import json,hashlib
import numpy as np
from custodian import inventory,qualify,folder,valid
import shutil


def check(x,msg):
    if not x:
        raise ValueError(msg)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seal():
    safe=qualify()
    check(safe==json.loads((folder/'screening.json').read_bytes()),'release drift')
    check(safe['masked_shortlist']==[6626,6650],'site protocol amendment required')
    arrays={}
    manifest={}
    previous=set()
    for accession in safe['masked_shortlist']:
        lib,sites=inventory(accession)
        sites.sort(key=lambda r:hashlib.sha256(f"p5-prelock-v1|{accession}|{r['id']}".encode()).digest())
        elements=lib['xrf_elements']
        check(sorted(lib['elements'])==sorted(elements),'element set')
        check(len(sites)==44 and len(set(s['position'] for s in sites))==44,'positions')
        for field in ('id','ele_file','xrd_raw_file','xrf_file'):
            group={r[field]for r in sites}
            check(len(group)==len(sites) and None not in group and not previous.intersection(group),'identity '+field)
            previous.update(group)
        for r in sites:
            n=len(r['xrf_concentration'])
            check(n==len(elements) and r['xrf_elements'][:n]==elements,'ordered axes')
            check(int(r['sample_library_id'])==accession,'library mapping')
            check(abs(r['fpm_sheet_resistance']*r['thickness']*r['fpm_conductivity']/10000-1)<.03,'sheet conversion')
            check(np.isfinite(r['fpm_conductivity']) and r['fpm_conductivity']>0,'valid target')
            check(np.isfinite(r['xyz_mm']).all(),'missing position')
        comp=np.array([s['xrf_concentration'] for s in sites],float)
        check(np.all(comp>=0) and np.isfinite(comp).all() and np.all(abs(comp.sum(1)-100)<.05),'fractions')
        x=comp/comp.sum(1,keepdims=True)
        check(len(np.unique(x,axis=0))==len(sites),'duplicate composition')
        xrd=np.array([s['xrd_intensity']for s in sites],float)
        check(xrd.shape==(44,661) and np.isfinite(xrd).all() and np.all(np.ptp(xrd,axis=1)>0),'XRD profiles')
        check(all(np.array_equal(r['xrd_angle'],sites[0]['xrd_angle']) for r in sites),'scan join')
        check(len({s['xrd_raw_file']for s in sites})==len(sites),'scan IDs')
        name='HTEM'+str(accession)
        arrays[name+'_x']=x
        arrays[name+'_spec']=xrd
        arrays[name+'_y']=np.array([s['fpm_conductivity']for s in sites],float)
        arrays[name+'_keys']=np.array([s['id'] for s in sites],int)
        manifest[name]=dict(n=len(x),source_elements=elements,channels=xrd.shape[1],duplicate_site_keys=0,
            opaque_id_digest=hashlib.sha256(arrays[name+'_keys'].astype('<i8').tobytes()).hexdigest(),
            tier='exploratory_initial',verified_repeats=0)
    directory=folder/'.local'/'run'
    directory.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(directory/'locked.npz',libraries=np.array(sorted(manifest)),**arrays)
    inputs={}
    for fn in ('experiment.py','locked.npz'):
        if fn=='experiment.py':
            shutil.copyfile(folder/fn,directory/fn)
        inputs[fn]=sha(directory/fn)
    plan=dict(schema_version=1,plan_id='P5htemV3p1',script='experiment.py',
              inputs=['locked.npz'],args=[],outputs=['histories.json.gz','ranks.bin.gz'])
    (directory/'run.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf8')
    return dict(snapshot=manifest,inputs=inputs,job=plan,job_sha256=sha(directory/'run.json'),
                protocol={f:sha(folder/f) for f in ('experiment.py','screening.json','EXECUTION.md',
                'roles.lock.json','records/design-2.json','records/eligibility-review-1.json')},
                leaks='Policy object receives kernel, prices through its horizon, opaque IDs and its own paid returns only. All candidate score matrices retained. Distinct paired searches share the same site records. No targeting by a numerical rank, no future record access by any acquisition code.')


if __name__=='__main__':
    path=folder/'execution.json'
    obj=seal()
    if path.exists():
        check(json.loads(path.read_bytes())==obj,'frozen inputs changed')
    else:
        path.write_bytes((json.dumps(obj,indent=2)+'\n').encode())
    print('sealed',list(obj['snapshot']),obj['job_sha256'][:10])
