"""Public HTEM snapshot custodian. Run outside policy environment. No labels in audit output."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time
import urllib.request
import numpy as np

folder=Path(__file__).resolve().parent
sealed=folder/'.local'/'vault'
api='https://htem-api.nlr.gov/api/'


def fetch(key):
    cached=sealed/(key.replace('?','_')+'.json')
    if not cached.exists():
        for t in range(3):
            try:
                req=urllib.request.Request(api+key,headers={'User-Agent':'Research P5-v3 academic data screening',
                                                           'Accept':'application/json'})
                with urllib.request.urlopen(req,timeout=24) as res:
                    content=res.read()
                json.loads(content)
                cached.parent.mkdir(parents=True,exist_ok=True)
                cached.write_bytes(content)
                break
            except Exception:
                if t==2:
                    raise RuntimeError('Incomplete archive request. No site may be removed.')
                time.sleep(3*(t+1))
    return json.loads(cached.read_bytes())


def roster():
    data=fetch('sample_library/?page=1')
    return sorted(int(r['id']) for r in data if all(r[k] for k in ('has_xrd','has_xrf','has_ele')))


def inventory(lib_id):
    lib=fetch('sample_library/'+str(lib_id))
    sites=lib['sample_ids']
    assert lib['data_access']=='public' and len(set(sites))==len(sites)
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(fetch,['sample/'+str(s) for s in sites]))
    return lib,rows


def valid(x):
    return type(x)in (float,int) and np.isfinite(x)


def coverage(lib,rows):
    assert all(str(row['sample_library_id'])==str(lib['id'])and row['id']==i
               for row,i in zip(rows,lib['sample_ids']))
    proto=Counter()
    fields=Counter()
    grids=[]
    for r in rows:
        for key in ('xrf_file','xrd_raw_file','ele_file','thickness','fpm_sheet_resistance','fpm_conductivity',
                    'absolute_temp_c','xrd_angle','xrd_intensity','xrf_concentration','xyz_mm'):
            fields[key]+=int(r.get(key) is not None)
        x=r['xrf_concentration'] or []
        g=r['xrd_angle'] or []
        h=r['xrd_intensity'] or []
        proto[len(x),len(g),len(h)]+=1
        if len(g)>0:
            grids.append(g)
    return dict(accession=lib['id'],quality_code=lib['quality'],elements=lib['elements'],
                linked_sites=len(rows),positions=len(set(r['position'] for r in rows)),
                present=dict(fields),array_footprints={str(k):n for k,n in proto.items()},
                same_grid=bool(grids) and all(np.array_equal(x,grids[0]) for x in grids),
                unique_electrical_files=len(set(r['ele_file'] for r in rows if r.get('ele_file'))),
                independent_repeat_verified=False)


def qualify():
    ids=roster()
    report=[]
    locked=[]
    for id in ids:
        lib,rows=inventory(id)
        record=coverage(lib,rows)
        reject=[]
        xrf=lib['xrf_elements']
        comp=np.array([r['xrf_concentration'] for r in rows],dtype=float)
        exact=all(len(r['xrf_elements'])>=len(xrf) and r['xrf_elements'][:len(xrf)]==xrf for r in rows)
        record.update(distinct_coords=len(set(tuple(r['xyz_mm'])for r in rows)),
                      distinct_recipes=len(np.unique(comp,axis=0)),
                      library_axis=xrf, library_matches=set(xrf)==set(lib['elements']),
                      channel_order_consistent=exact,
                      xrf_valid=bool(np.isfinite(comp).all() and comp.min()>=0 and
                                     np.all(abs(comp.sum(axis=1)-100)<.05) and comp.shape[1]==len(xrf)),
                      processing_temperature_count=len({r['absolute_temp_c'] for r in rows if r['absolute_temp_c'] is not None}),
                      failures_ledger='site-linked electrical and diffraction file references checked; no independent repeated events documented',
                      attempts_xrd_files=len(set(r['xrd_raw_file']for r in rows if r.get('xrd_raw_file'))),
                      spectral_arrays=sum(len(r['xrd_angle'] or [])==len(r['xrd_intensity'] or [])>=256
                             and np.isfinite(r['xrd_intensity']).all() and np.ptp(r['xrd_intensity'])>0 and
                             np.all(np.diff(r['xrd_angle'])>0) for r in rows),
                      thickness_conversion_checks=sum(1 for r in rows if all(valid(r[k])and r[k]>0 for k in
                                     ['fpm_conductivity','fpm_sheet_resistance','thickness']) and
                                     abs(r['fpm_conductivity']*r['fpm_sheet_resistance']*r['thickness']/10000-1)<.03))
        n=len(rows)
        if n<28 or min(record[k]for k in ('positions','distinct_recipes','distinct_coords',
                                'attempts_xrd_files','unique_electrical_files'))!=n:
            reject.append('join or channel attempts')
        if not record['library_matches'] or not record['channel_order_consistent'] or not record['xrf_valid']:
            reject.append('composition fields')
        if record['processing_temperature_count']!=1 or record['present']['absolute_temp_c']!=n:
            reject.append('processing temperature')
        if not record['same_grid'] or record['spectral_arrays']!=n:
            reject.append('grid or archive footprint')
        if record['present']['fpm_conductivity']!=n or record['thickness_conversion_checks']!=n:
            reject.append('incomplete initial or conversion evidence')
        record['initial_pilot_exclusions']=reject
        check=hashlib.sha256()
        for key in [f'sample_library/{id}']+['sample/'+str(i) for i in lib['sample_ids']]:
            check.update((sealed/(key+'.json')).read_bytes())
        record['snapshot_sha256']=check.hexdigest()
        report.append(record)
        if not reject:
            locked.append(id)
        if len(locked)>=2:
            break
        if id>=6651:
            break
    return dict(query=api+'sample_library/?page=1',
                index_sha256=hashlib.sha256((sealed/'sample_library/_page=1.json').read_bytes()).hexdigest(),
                records=len(fetch('sample_library/?page=1')), flagged=len(ids),
                screen='First seven numeric library IDs with XRD, XRF and electrical flags. No conductivity magnitude criterion. Stop at first two meeting uniform deposition-temperature, intact pairing, supported axes, complete documented profiles and initial transport plus unit consistency. Underlying source availability can be selective. Only the official library axis is used. Per-sample element vocabulary may contain trailing unused entries. The first entries must match the ordered declared library axis. No substitution if provenance remains uncertain.',
                stage='Initial-reading candidate audit only. No independent same-site repeats certified. Original protocol order and pool checks required. Cost schedules are hypothetical.',
                unresolved='API lacks individual repeat history and full calibration, local footprint, instrument thresholds and precise test temperature audit. Room-temperature four-probe transport at library scope is assumed for feasibility. absolute_temp_c is treated as processing metadata, not transport temperature. Numerical conversion is cross-checked against 1e4/(micron thickness times sheet resistance). Treat native units as provisional where documentation incomplete.',
                screened=report,masked_shortlist=locked)


if __name__=='__main__':
    result=qualify()
    dest=folder/'screening.json'
    if dest.exists():
        assert result==json.loads(dest.read_bytes())
    else:
        dest.write_bytes((json.dumps(result,indent=2,default=lambda x:x.item())+'\n').encode())
    for r in result['screened']:
        print(r['accession'],r['spectral_arrays'],r['initial_pilot_exclusions'])
    print('Provisional choice',result['masked_shortlist'])
