"""Inventory without using candidate outcomes or earlier pilot winners."""
import json
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from custodian import fetch,roster,folder


def report():
    rows=fetch('sample_library/?page=1')
    ids=set(roster())
    groups=defaultdict(list)
    for r in sorted(rows,key=lambda x:int(x['id'])):
        if r['id']in ids and r['id']not in {6626,6650} and r['deposition_initial_temp_c'] is not None and r['deposition_substrate_material']:
            label=tuple(sorted(r['elements'])),r['deposition_initial_temp_c'],r['deposition_substrate_material']
            groups[label].append(r['id'])
    candidates=[]
    for (symbols,temp,substrate),accessions in sorted(groups.items(),key=lambda t:(-len(t[1]),t[0])):
        if len(accessions)<4:
            break
        with ThreadPoolExecutor(3)as pool:
            details=list(pool.map(fetch,['sample_library/'+str(i)for i in accessions]))
        batches=[]
        for row in details:
            if row['data_access']!='public':
                continue
            fields=['deposition_compounds','deposition_gases','deposition_growth_pressure_mtorr',
                    'deposition_sample_time_min','deposition_base_pressure_mtorr','deposition_power',
                    'deposition_gas_flow_sccm','deposition_initial_temp_c']
            batches.append(dict(accession=row['id'],n=len(row['sample_ids']),xrf=row['xrf_elements'],
                                protocol={q:row.get(q)for q in fields}))
        candidates.append(dict(elements=symbols,temperature=temp,substrate=substrate,
              n_records=sum(t['n']for t in batches),libraries=batches))
    return dict(scope='HTEM joint XRF, XRD and electrical flags. Exclude original accessions 6626 and 6650. Common listed element set, substrate and initial process temperature, four or more spreads before any release. Capacities are upper bounds only. No property outcomes inspected.',
        families=candidates, flagged=len(ids))


if __name__=='__main__':
    r=report()
    path=folder/'scale'/'pool-index.json'
    if path.exists():
        assert r==json.loads(path.read_bytes())
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes((json.dumps(r,indent=2)+'\n').encode())
    print('Groups:',[(f['elements'],f['n_records']) for f in r['families']])
