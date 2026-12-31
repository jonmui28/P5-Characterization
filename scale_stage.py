"""Separate study amendment for characterization at zero marginal cost per paid site."""
import sys, json
import copy
from plan import run,home,read,mr
from pilot import assess

policy=read(home/'scale/price.json')


def selection(invoke):
    brief=invoke('scale-intake','research_intake',policy)
    brief=copy.deepcopy(brief)
    refs=invoke('archive-search','literature_researcher',read(home/'archive-search.json'))
    base=read(home/'records/design-2.json')['result']
    brief['question']=policy['question']
    brief['constraints']=list(dict.fromkeys(policy['constraints']+brief['constraints']))
    eligibility=read(home/'scale/pool-index.json')
    groups=[]
    for g in eligibility['families']:
        groups.append(dict(chemistry=g['elements'],temperature=g['temperature'],substrate=g['substrate'],
                           accessions=[k['accession']for k in g['libraries']],size_bound=g['n_records'],
                           processing_protocols=len(set(str(k['protocol'])for k in g['libraries'])),
                           xrf_channel_orders=[list(k)for k in sorted(set(tuple(map(str,z['xrf']))for z in g['libraries']))]))
    methods=[policy['context'],'Masked library inventory '+json.dumps(groups),
             'Original search rules with changed eligibility, price and endpoint below. Reuse all numerical settings and arms. The user price supersedes all old price schedules and an independent repeat can never be inferred from an initial lookup.']+base['controls'][4:10]
    prior=review=None
    for i in range(1,4):
        patch=None
        if review is not None:
            sc=mr.SCHEMAS[mr.load_role('experimental_designer').metadata.input_schema].model_json_schema()
            names,=[list(obj['properties'])for name,obj in sc['$defs'].items()
                    if 'Revision' in name or 'Correction' in name]
            first,second=names
            patch={first:prior,second:review}
        prior=invoke(f'scale-design-{i}','experimental_designer',
                     dict(brief=brief,available_methods=methods,revision=patch,literature=refs))
        for_review=copy.deepcopy(brief)
        for_review['constraints']+=methods
        review=invoke(f'scale-review-{i}','plan_reviewer',dict(brief=for_review,design=prior,
                      previous_review=review,literature=refs))
        if review['verdict'] in ('ready','approved','accept'):
            return i
        if review['verdict']!='revise':
            break
    raise SystemExit('No accepted amendment')


def execute(stage,invoke):
    if stage=='scale':
        return selection(invoke)
    if stage=='custody':
        inventory=read(home/'scale/inventory.json')
        rank=read(home/'records/scale-design-2.json')['result']
        outcome_blind=[]
        for f in inventory['custodian_checks']:
            h={k:v for k,v in f.items() if k!='accessions'}
            h['accessions']=[{k:v for k,v in s.items() if k not in ('raw_xrd_ids','file_links','xrf_ids','nondegenerate_profiles')}for s in f['accessions']]
            outcome_blind.append(h)
        return assess(invoke,stage,
             'Confirm a specific larger library choice for the scientist for a composition-cost test. What are its site ceiling, distinct recipe evidence and conditions of use? Independently audit the priority order and release decisions. State the total numerical budget and what v3 should do next. Treat the selection, comparability, measurement status, cost lock and approval as separate questions. No model scores or site outcomes supplied.',
             dict(request=policy,selection=dict(controls=rank['controls'][:10],stops=rank['stopping_rule']),
                  conditions=read(home/'scale/composition-price.json'),
                  measured_inventory=dict(frames=outcome_blind),
                  release=dict(scale='Same pinned HTEM API metadata and known fields as in the pilot. New time-stationary masked extraction with checksums. Never select by numerical conductivity, availability, incoming profiles, replay outcome or old scores. Number of attempted site slots does not establish valid readings. Benchmarks are historical, not physical spending.',
                   temperature='Ba-Cu-S sample_library header temperature 300. Observed site temperature field has 4 documented settings on each spread, labelled 230.6, 248.8, 310.7 and 412.6 deg C. Interpretation of this field relative to deposition versus processing is open. No verification of thermal equivalence is available. Matching setpoints do not ensure matched thermal histories.',
                   transport='Only a single archived property field linked per site, no prospectively verified repeats, no independent attempt ordering, no protocol and calibration manifest permitting a definitive comparison yet.',
                   matching='Treat provisional composition keys rounded to fraction 0.001 as counts only. No certified increment. Data fields with null axes in reserves are unresolved. Do not extrapolate the Ba primary decision to a qualified reserve. Do not repurpose or unlock earlier screens. No fabricated results.')))
    if stage=='scaleout':
        return assess(invoke,stage,
               'Did high-dimensional structure improve what was discovered in this larger fixed pool, when the only scarce resource is additional compositions? What particular pattern would prompt a new experiment? Distinguish ranking from actual improvement. No unsupported physical claims.',
               dict(cost=policy,**read(home/'scale/summary.json')))
    return run(stage,invoke)


if __name__=='__main__':
    import plan
    plan.run=execute
    plan.main(sys.argv[1])
