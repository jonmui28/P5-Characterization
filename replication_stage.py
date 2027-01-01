"""Locked v3 handoffs on the explicitly allowed synthetic P5 mechanism study."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'replication/brief.json')


def design(invoke,amended=False):
    brief=deepcopy(invoke('fresh-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    methods=[request['context']]+read(home/'records/maps-design-2.json')['result']['controls'][6:10]+[
        'Use only the previous approved policy mechanics above. The new brief fixes this campaign. Address assumptions, the repeat score, tie breakdown, paired contrasts, study-level inference and isolation of the two rescaled arms. Run the frozen search policies, with no laboratory actions.']
    prior=review=None
    if amended:
        prior_methods=methods
        # Separate protocol amendment after the missing historical evidence was recovered.
        evidence=read(home/'replication/precedent.json')
        methods=[request['context'],str(evidence)]+[c for c in prior_methods if 'six 'not in c]
        brief['constraints']+=[str(evidence),
            'The controlling historical endpoint has been recovered verbatim from the locked code. State it as definitive. Issue the full operative addendum incorporating reviewed controls, generator, allocation and score. Numerical data are still sealed.']
        prior=read(home/'records/fresh-design-3.json')['result']
        review=read(home/'records/fresh-review-3.json')['result']
    prefix='amend-' if amended else 'fresh-'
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
    raise SystemExit('Unresolved synthetic plan')


def campaign(stage,invoke):
    if stage=='amend':
        return design(invoke,amended=True)
    if stage=='fresh':
        return design(invoke)
    if stage=='transfer':
        return assess(invoke,stage,
            'Interpret the independent simulated libraries under the registered goals. What really improved the end result and what was the downside? Distinguish the optimizer from the v3 methodology, library from start uncertainty and synthetic from real materials. Give a next test consistent with the constraints.',
            dict(protocol=request,**read(home/'replication/evidence.json')))
    return run(stage,invoke)


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
