"""Custodian metadata and quality screen for all study strata. Never use ranks or property labels for source selection."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from custodian import inventory,fetch,folder,coverage,sealed
import hashlib

out=folder/'scale'
catalog=json.loads((out/'pool-index.json').read_bytes())


def summary(i):
    lib,rows=inventory(i)
    stats=coverage(lib,rows)
    site_axes=sorted({tuple(a for a in s['xrf_compounds'] if a) for s in rows})
    concentrations=[r['xrf_concentration']or [] for r in rows]
    selected=list(filter(None,lib['xrf_compounds']))
    n=len(rows)
    def cv(r):
        try:
            t=float(r['thickness'])
            a=float(r['fpm_conductivity'])
            q=float(r['fpm_sheet_resistance'])
            return t>0 and q>0 and a>0 and abs(q*t*a/10000-1)<.03
        except (ValueError,TypeError):
            return False
    def comp(r):
        return bool(1<len(r)<=4 and all(type(v) in (float,int) and np.isfinite(v) for v in r) and min(r)>=0 and abs(sum(r)-100)<.05)
    def valid_profile(r):
        val=r['xrd_intensity'] or []
        return len(val)==len(r['xrd_angle'] or [])>=256 and all(type(v)in (float,int) and np.isfinite(v)for v in val) and np.ptp(val)>0
    digest=hashlib.sha256()
    for key in ['sample_library/'+str(i)]+['sample/'+str(s) for s in lib['sample_ids']]:
        digest.update((sealed/(key+'.json')).read_bytes())
    stats.update(xrf_declared=selected,site_fields=site_axes,
        dimensions=sorted(set(map(len,concentrations))), valid_recipes=sum(1 for x in concentrations if comp(x)),
        protocols=len(set(s.get('absolute_temp_c')for s in rows)),processing_matches=all(
           s.get('absolute_temp_c')==lib.get('deposition_initial_temp_c') for s in rows),
        conditions_recorded=sum(1 for s in rows if s.get('absolute_temp_c')is not None),
        consistent_transport=sum(1 for s in rows if cv(s)),positions_verified=len({tuple(s['xyz_mm']or [])for s in rows}),
        nondegenerate_profiles=sum(1 for s in rows if valid_profile(s)),
        raw_xrd_ids=len(set(s['xrd_raw_file']for s in rows if s.get('xrd_raw_file'))),
        xrf_ids=len(set(s['xrf_file']for s in rows if s.get('xrf_file'))),record_sha256=digest.hexdigest())
    return stats


if __name__=='__main__':
    for g in [catalog['families'][i]for i in (2,1,3)]:
        for r in g['libraries']:
            i=r['accession']
            dest=sealed/'masked'/f'{i}.json'
            dest.parent.mkdir(exist_ok=True)
            if not dest.exists():
                kept=summary(i)
                dest.write_bytes((json.dumps(kept,indent=2,default=lambda x:x.item())+'\n').encode())
            k=json.loads(dest.read_bytes())
            print(i,k['dimensions'],k['site_fields'][:1],k['valid_recipes'],k['protocols'],k['consistent_transport'],
                  k['nondegenerate_profiles'],k['raw_xrd_ids'],flush=True)
