"""Source custodian. Creates anonymous pools in the ignored working area, never the agent inbox."""
from pathlib import Path
import sys
import io
import json
import hashlib
import zipfile
from datetime import datetime

import numpy as np
import pandas as pd

M=Path(__file__).resolve().parent
P=M.parent
S=P/'library-screen'
sys.path.insert(0,str(S))
import coverage as archive
sys.path.insert(1,str(P))
CACHE=P/'.local'/'measured'
FAMILIES=json.loads((S/'inventory.json').read_bytes())['libraries']


def require(ok,why):
    if not ok:
        raise ValueError(why)


def store(p,doc):
    data=(json.dumps(doc,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
    if p.exists():
        require(p.read_bytes()==data,'snapshot drift '+p.name)
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def normalize(raw):
    c=np.asarray(raw,dtype=float)
    require(c.shape[0]==342 and np.isfinite(c).all(),'composition coverage')
    require(abs(c.sum(axis=1)-100).max()<.51,'fraction basis')
    keys=c/c.sum(axis=1,keepdims=True)
    good=(c>=0).all(axis=1)
    return keys,good


def pool(j,keys,allowed,site,signals,raw,native,score,aux):
    """Define a roster using composition only, then test archive masks. All IDs ascend."""
    row=FAMILIES[j]
    ids=np.flatnonzero(allowed)
    roster=[]
    seen=set()
    for i in ids:
        recipe=tuple(np.round(keys[i],3))
        if recipe not in seen:
            roster.append(int(i))
        seen.add(recipe)
    count=len(np.unique(keys[ids].round(2),axis=0))
    require((len(roster),count)==(row['keys_0p1_at_pct'],row['keys_1_at_pct']),'precision')
    require(len(roster)>=132 and np.array_equal(ids,roster),'coverage condition')
    require(np.isfinite(signals).all()and np.all(np.ptp(signals,axis=1)>0),'profile')
    arrays=dict(fractions=keys[roster],profile=signals[roster],ids=site[roster],
                value=score[roster],record=native[roster],secondary=aux[roster],raw=raw[roster])
    for name,v in arrays.items():
        require(len(v)==len(roster) and not np.isinf(v).any(),name)
    name='library'+str(j)+'.npz'
    payload=CACHE/name
    if not payload.exists():
        np.savez_compressed(payload,**arrays)
    hashes={k:hashlib.sha256(x.tobytes()).hexdigest() for k,x in arrays.items()}
    with np.load(payload,allow_pickle=False)as z:
        require(set(z.files)==set(arrays) and all(np.array_equal(arrays[k],z[k],equal_nan=True) for k in z.files),'changed library')
    slot=[np.random.Generator(np.random.PCG64(51000+10000+100*j+r)).choice(len(roster),8,replace=False).tolist()
          for r in range(1,21)]
    release=json.loads((S/'inventory.json').read_bytes())['releases'][int(j>0)]
    meta=dict(kind='experimental archive',index=j,key=row['key'],sites_before=342,sites_retained=len(roster),
        distinct_coarse=count,chemistry_screen='Reject negative composition only, then deduplicate by metal fractions with ties-to-even rounding at .001. No target masks used for roster.',
        repeated_starts=len(slot),shared_sets=len(set(map(tuple,slot))),profile_count=len(roster),xrd_bins=signals.shape[1],
        metadata=release['doi'],license=release['license'],channels='Every site has a paid composition and diffraction profile, independently addressed.',
        units='room temperature reported probe R, archive units' if not j else 'published mean HER current density at -0.2 V vs RHE in A/cm^2',
        usable_target_count=int(np.isfinite(arrays['value']).sum()),unusable_charged=int((~np.isfinite(arrays['value'])).sum()),
        action_mask_public=False,attempt_price=1,job_file=name,job_sha256=sha(payload),array_sha256=hashes)
    require(meta['shared_sets']==20,'paired starts')
    return meta


def oxide():
    chemistry=archive.dfz('EDX','metals.csv',sep=';')
    xy=archive.dfz('HTTS','coordinates.csv',index_col=0)
    table=archive.dfz('HTTS','Resistivity.csv',sep=';')
    key,allowed=normalize(archive.numeric(chemistry[['Co','Ni','La']]))
    require(np.array_equal(chemistry[['x','y']].values,xy[['x','y']].values),'EDX order')
    require(np.array_equal(table[['x','y']].values,xy[['x','y']].values.repeat(30,axis=0)),'probe order')
    require(np.array_equal(xy.index,np.arange(342)) and xy[['x','y']].drop_duplicates().shape[0]==342,'area ID')
    times=pd.to_datetime(table.time,format='mixed')
    require(times.is_unique and times.is_monotonic_increasing and times.notna().all(),'first event')
    paths=dict(archive.traces())
    raw=np.vstack([np.loadtxt(io.BytesIO(paths[k]),skiprows=1)[:,1] for k in xy.index])
    values=archive.numeric(table[['R']]).to_numpy().reshape(342,30)
    require(np.isfinite(values).all()and values.shape==(342,30),'finite attempts')
    first=values[:,0].copy()
    medians=np.median(values,axis=1)
    def logscore(v):
        result=np.full(len(v),np.nan)
        result[v>0]=-np.log(v[v>0])
        return result
    entry=pool(0,key,allowed,xy.index.to_numpy(),raw,values,first,logscore(first),logscore(medians))
    entry.update(total_rows=len(table),table_order='Times strictly increasing globally and within each block; no duplicate times. First row is earliest by recorded time per 30-row group. Median of all 30 first, then require positive; no cherry-picking. Same purchase set sensitivity only.',
        identity='EDX and HTTS archive sample 10669; XY filenames and internal frame names 0010669-000 through 341. Metal fractions exclude oxygen. EDX/HTTS coordinates match exactly; 0-based index in coordinate CSV equals numerical suffix. No synthetic profile, no resampling.',
        bounds='No site-specific oxygen inference. No material conductivity conversion. Hash of source index covers individual trace files. Adsorbed/disjoint probe event handling is not independent confirmation.')
    return entry


def alloys():
    record=17525327
    coords=pd.read_csv(archive.artifact(record,'Coordinates.csv'),index_col=0)
    entries=[]
    with archive.arch(record,'XRD dataset.zip') as xx,archive.arch(record,'EDX dataset.zip') as ex,archive.arch(record,'HER Activity data.zip') as hx:
        for j,item in enumerate(FAMILIES[1:],1):
            code=item['key']
            profile,=[t for t in xx.namelist() if t.startswith(code+'_')]
            response,=[t for t in hx.namelist() if t.startswith(code+'_')]
            comp=pd.read_csv(io.BytesIO(ex.read(code+'_EDX.csv')),index_col=0)
            y=pd.read_csv(io.BytesIO(hx.read(response)),index_col=0)
            x=pd.read_csv(io.BytesIO(xx.read(profile)),index_col=0)
            x.columns=x.columns.astype(int)
            require(comp.index.equals(coords.index)and comp.index.equals(x.columns),'linked ID')
            require(list(coords.index)==list(range(1,343))and y.index.is_unique and y.index.isin(coords.index).all(),'HER ID')
            require(set(comp.columns)==set(code.split('-')) and '0.2' in y.columns[0] and 'RHE'in y.columns[0],'units')
            require(len(y)==item['observed']and np.isfinite(y.values).all() and (y.values<0).all(),'cathodic')
            key,allowed=normalize(comp[code.split('-')])
            target=y.iloc[:,0].reindex(comp.index).to_numpy(float)
            entry=pool(j,key,allowed,comp.index.to_numpy(),x.T.to_numpy(),target[:,None],target,-target,np.full(342,np.nan))
            entry.update(identity='Volume EDX, XRD columns, coordinates and HER labels joined on exact system string and integer MA. Same composition gradient site keys; copy matching must be considered independently.',
                endpoint='Signed cathodic convention confirmed on all published labels. Magnitudes numerically compatible at unit factor one with the A/cm^2 reports in the primary publication. CSV header does not give area conversion. No private recalculation of contact areas. No area or missing value repair.',
                produced='Three consecutive copies in same deposition sequence'if j==3 else 'Copies including different deposition runs; actual-profile pairing remains conditional.')
            entries.append(entry)
    return entries





if __name__=='__main__':
    require(__debug__,'assertions enabled')
    CACHE.mkdir(exist_ok=True,parents=True)
    archive.main()
    roster=[oxide(),*alloys()]
    for p in roster:
        print(p['key'],p['sites_retained'],p['profile_count'],p['usable_target_count'],p['unusable_charged'])
    store(M/'catalog.json',dict(real=True,stage='enrollment only. Not an execution approval',inputs=roster,
        loader=sha(Path(__file__)),audit=sha(S/'inventory.json'),baseline=sha(P/'experiment.py')))
