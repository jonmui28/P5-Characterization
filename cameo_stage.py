"""Independent v3 review of the paired P5 CAMEO comparison."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'cameo/brief.json')


def design(invoke):
    brief=deepcopy(invoke('cmap-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    methods=[request['context']]
    prior=review=None
    prefix='cmap-'
    for i in range(1,4):
        patch=None
        if review is not None:
            schema=mr.SCHEMAS[mr.load_role('experimental_designer').metadata.input_schema].model_json_schema()
            names,=[list(obj['properties'])for name,obj in schema['$defs'].items()
                    if 'Revision' in name or 'Correction' in name]
            first,second=names
            patch={first:prior,second:review}
        prior=invoke(f'{prefix}design-{i}','experimental_designer',
                     dict(brief=brief,available_methods=methods,revision=patch,literature=docs))
        entire=deepcopy(brief)
        entire['constraints']+=methods
        review=invoke(f'{prefix}review-{i}','plan_reviewer',
                     dict(brief=entire,design=prior,previous_review=review,literature=docs))
        if review['verdict']in ('ready','accept','approved'):
            return i
        if review['verdict']!='revise':
            break
    raise SystemExit('Unresolved gate design')


def campaign(stage,invoke):
    if stage=='cmap':
        return design(invoke)
    if stage=='ccheck':
        return assess(invoke,stage,
            'Evaluate archive eligibility and methodological differences for the two previously approved systems only. Include a finding with claim exactly CLEAR <key> or HOLD <key> per frame. Review prospective method limits, masking, budget, comparability, held systems and joins before any numerical access. No data calls.',
            dict(protocol=request,design=approved(),**read(home/'measured/custody.json')))
    if stage=='clift':
        return assess(invoke,stage,
            'Review earlier HOLD on both public records with the completed fresh reconciliation receipts and implementation under the accepted design. No additional evidence collection. Respect every physical limitation. Include a single finding per archive with claim exactly CLEAR <key> or HOLD <key> using ASCII key, plus reasons elsewhere. Evaluate only whether prospective masked public algorithm transfer is now supported under conditional execution lock. Public joins from prior release limit the scope to recorded-index search. The execution lock will bind your disposition, immutable worker and preflight before launch.',
            dict(protocol=request,design=approved(),prior=read(home/'records/ccheck-analysis-1.json')['result'],
                 preflight=read(home/'cameo/checks.json'),**read(home/'measured/custody.json')))
    if stage=='cscore':
        return assess(invoke,stage,
            'Compare both CAMEO adaptations with previous C and B and J. Discuss matched effects and hit frequency, search timing, data limitations, method differences and sensitivity. No new data or tuning.',
            dict(protocol=request,design=approved(),evidence=read(home/'cameo/report.json')))
    return run(stage,invoke)


def approved():
    p=sorted((home/'records').glob('cmap-review-*.json'))[-1]
    assert read(p)['result']['verdict']in ('approved','accept','ready')
    return read(p.with_name(p.name.replace('review','design')))['result']


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
