"""Independent v3 review of the paired P5 CAMEO comparison."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'handoff/brief.json')


def design(invoke):
    brief=deepcopy(invoke('hplan-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    methods=[request['context']]
    prior=review=None
    prefix='hplan-'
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
    if stage=='hplan':
        return design(invoke)
    if stage=='hscore':
        return assess(invoke,stage,
            'Review the closer persistent CAMEO transfer. What is the paired outcome, sensitivity to the control and archive best, role of the earlier recurrent gate, scientific limits and implications? A conditional release is sufficient for retrospective scope. Missing evidence must be explicit. No tuning or new calls.',
            dict(protocol=request,design=approved(),evidence=read(home/'handoff/packet.json')))
    return run(stage,invoke)


def approved():
    p=sorted((home/'records').glob('hplan-review-*.json'))[-1]
    assert read(p)['result']['verdict']in ('approved','accept','ready')
    return read(p.with_name(p.name.replace('review','design')))['result']


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
