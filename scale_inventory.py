"""Outcome-blind membership audit. Primary inventory, composition identity and protocol checks only."""
from pathlib import Path
import collections
import json
import hashlib
import numpy as np

from custodian import inventory,folder,sealed
from scale_custody import catalog
from scale.account import canonical


root=folder/'scale'


def check(test,message):
    if not test:
        raise ValueError(message)


def inspect_frame(frame):
    stats=[]
    groups=collections.defaultdict(list)
    profiles=set()
    samples=set()
    byprotocol=collections.defaultdict(set)
    all_joins=collections.defaultdict(list)
    for r in sorted(frame['libraries'], key=lambda s:s['accession']):
        accession=r['accession']
        lib,rows=inventory(accession)
        declared=[item for item in lib['xrf_elements']or []if item]
        v=json.loads((sealed/'masked'/f'{accession}.json').read_bytes())
        axis=collections.Counter()
        degrees=collections.Counter()
        counts=collections.Counter()
        recipe=[]
        for row in rows:
            raw=row['xrf_concentration']or []
            axis[tuple(e for e in row['xrf_elements']or []if e)]+=1
            degrees[row['absolute_temp_c']]+=1
            for label,codes in [('XRF','xrf_file'),('XRD','xrd_raw_file'),('transport','ele_file')]:
                counts[label]+=int(bool(row.get(codes)))
            if not (raw and all(type(u)in (int,float) and np.isfinite(u) and u>=0 for u in raw)
                    and abs(sum(raw)-100)<.05 and sum(raw)>0):
                continue
            if len(raw)==len(declared):
                recipe.append((int(row['id']),raw,row['absolute_temp_c']))
        profile_ids=set(row['xrd_raw_file']for row in rows if row['xrd_raw_file'])
        q=rows[0]['xrd_angle']
        if q:
            profiles.add(hashlib.sha256(np.asarray(q,dtype='<d').tobytes()).hexdigest())
        axis_match=(set(axis)=={tuple(declared)} and len(recipe)==len(rows)
              and set(declared)==set(frame['elements']) and len(declared)==len(frame['elements']))
        if any(k['id']in samples for k in rows):
            raise ValueError('duplicate global sample ID')
        samples.update(k['id']for k in rows)
        check(len(set(r['id']for r in rows))==len(rows)and
              all(r['sample_library_id']==accession for r in rows),'join')
        proto=tuple(json.dumps(i,sort_keys=True)for i in (r['protocol'],lib['deposition_substrate_material']))
        byprotocol[proto].add(accession)
        for code,raw,temp in recipe:
            if axis_match:
                key=canonical(declared,raw,3)
                groups[key].append((accession,code,temp))
                all_joins[temp].append(key)
        hz=hashlib.sha256()
        for key in ['sample_library/'+str(accession)]+['sample/'+str(i)for i in lib['sample_ids']]:
            hz.update((sealed/(key+'.json')).read_bytes())
        check(hz.hexdigest()==v['record_sha256'],'snapshot changed')
        counts_by_axis=[dict(symbols=list(e),positions=n)for e,n in axis.items()]
        stats.append(dict(accession=accession,positions=len(rows),file_links=dict(counts),
            xrf_library=declared,site_axis=counts_by_axis,arrays=len(v['dimensions'])==1,
            all_declared_channels=bool(axis_match),mapped_concentrations=len(recipe),
            recorded_temperatures=sorted(p for p in degrees if p is not None),temperature_multiplicity=sorted(degrees.values()),
            grid_shared_within=v['same_grid'],distinct_profile_files=len(profile_ids),
            grid_points=len(q or []),record_sha256=v['record_sha256']))
    n=sum(j['positions'] for j in stats)
    exact=all(j['all_declared_channels']for j in stats)
    receipt=dict(elements=frame['elements'],headers=frame['temperature'],substrate=frame['substrate'],
              total_positions=n,spreads=len(stats),
              grid_signatures=len(profiles),accessions=stats,source_only_counts=True,
              full_positive_element_mapping=exact,
              same_documents=[sorted(items)for items in byprotocol.values()],
              common_fields='Identity, ordered axes, instrument files and protocol metadata only. No conductivity or optimization values used for eligibility.',
              unknowns=['Independent repeat-attempt manifest','documented reporting increment and precision',
                        'cross-instrument footprints and first-event ordering',
                        'temperature field provenance at each site, processing comparability',
                        'composition versus batch or temperature confounding'])
    if exact:
        # Report a sensitivity table. Do not set resolution using these counts.
        sensitivity={}
        for level in (2,3,4):
            vectors=[]
            for q in stats:
                lib,rows=inventory(q['accession'])
                vectors.extend(canonical(lib['xrf_elements'],site['xrf_concentration'],level)for site in rows)
            sensitivity[str(level)]=len(set(vectors))
        reps=[min(v)for v in groups.values()]
        kept=collections.Counter(row[0] for row in reps)
        receipt.update(fraction_precision_sensitivity=sensitivity,
            provisional_fraction_decimals=3, provisional_keys=len(reps),
            excess_positions=n-len(reps), representatives_per_accession=dict(sorted(kept.items())),
            distinct_key_limit_if_temperature_fixed=max(len(set(keys))for keys in all_joins.values()),
            temperatures=len(all_joins), disjoint_pilot_element_sets=True,
            membership_sha256=hashlib.sha256(json.dumps(sorted(groups.items()),sort_keys=True).encode()).hexdigest())
        for k in (6626,6650):
            lib,sites=inventory(k)
            check(not {canonical(lib['xrf_elements'],s['xrf_concentration'],3) for s in sites}.intersection(groups),
                  'pilot overlap')
    return receipt


def finalize():
    # Frozen priorities from the accepted role proposal. Index order differs from review order.
    plans=json.loads((folder/'records'/'scale-design-2.json').read_bytes())['result']
    ranked=[catalog['families'][j] for j in [2,1,3]]
    for j,a in enumerate(ranked):
        check(all(str(m['accession'])in plans['controls'][min(j,1)] for m in a['libraries']),'planner identity')
    return dict(convention='One credit for any distinct composition committed, including starts and failures. No extra debit for one or many measurements on an already purchased specimen. Characterization stays hidden before selection.',
       policy_sha256=hashlib.sha256((root/'composition-price.json').read_bytes()).hexdigest(),
       results_consulted=False,measurements=0,
       accounting='Twenty matched campaigns x seven policies x 32 attempts. No repeats counted, no new laboratory work.',
       provisional_only='Rounding at 3 decimals of total composition fraction is a scenario equivalent to a 0.1 percentage point increment. Display precision is not proof of experimental resolution. It must be independently documented before release.',
       custodian_checks=[inspect_frame(g)for g in ranked])


if __name__=='__main__':
    findings=finalize()
    report=root/'inventory.json'
    if report.exists():
        check(json.loads(report.read_bytes())==findings,'release drift')
    else:
        report.write_bytes((json.dumps(findings,indent=2,ensure_ascii=False)+'\n').encode())
    print([(c['substrate'],c['total_positions'],c['grid_signatures'],
            c.get('fraction_precision_sensitivity'),c.get('distinct_key_limit_if_temperature_fixed'))
            for c in findings['custodian_checks']])
