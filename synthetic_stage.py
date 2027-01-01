"""Locked v3 handoffs on the explicitly allowed synthetic P5 mechanism study."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'mechanism/brief.json')


def design(invoke):
    brief=deepcopy(invoke('maps-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    parent=read(home/'records/design-2.json')['result']['controls']
    config=read(home/'records/scale-design-2.json')['result']['controls']
    methods=[request['context'],'Earlier synthetic plan, now authorized in its purpose-built synthetic lane. The code for seven policies will reuse the archived strategy implementation.']+parent[13:16]+[
            'The composition-only tariff is the only current price and initial readings at 32 remain the main outcome. Original model and matched design conventions follow. Real release eligibility and public source custody stay separate. Do not import any earlier scores.']+config[7:13]+[
            'Bootstrap starts within a fixed map by PCG64(81032), 10,000 matched samples reusing common draws for arms and paired mechanisms. Explicitly label comparisons as conditional on fixed maps. For a masked campaign 51000 plus slot seeds the same eight starts across all arms and five maps, PCG64, NumPy choice without replacement from integer IDs 0 to 230 inclusive. Use the registered lexicographic ID for ties. Explicitly freeze the two repeat nominations by initial conductivity before releasing either repeat. Repeat and latent values never affect acquisition.']
    prior=review=None
    for i in range(1,4):
        patch=None
        if review is not None:
            schema=mr.SCHEMAS[mr.load_role('experimental_designer').metadata.input_schema].model_json_schema()
            names,=[list(obj['properties'])for name,obj in schema['$defs'].items()
                    if 'Revision' in name or 'Correction' in name]
            first,second=names
            patch={first:prior,second:review}
        prior=invoke(f'maps-design-{i}','experimental_designer',
                     dict(brief=brief,available_methods=methods,revision=patch,literature=docs))
        entire=deepcopy(brief)
        entire['constraints']+=methods
        review=invoke(f'maps-review-{i}','plan_reviewer',
                     dict(brief=entire,design=prior,previous_review=review,literature=docs))
        if review['verdict']in ('ready','accept','approved'):
            return i
        if review['verdict']!='revise':
            break
    raise SystemExit('Unresolved synthetic plan')


def campaign(stage,invoke):
    if stage=='maps':
        return design(invoke)
    if stage=='mechanism':
        return assess(invoke,stage,
            'Interpret the five controlled synthetic maps. What changed with boundary weighting and with shared information under composition-only pricing? Give the most informative next step using the evidence, not a retrospective policy revision. Distinguish linkage, predictability, optimization gains and negative controls. Make no empirical conductivity claim.',
            dict(protocol=request,**read(home/'mechanism/evidence.json')))
    return run(stage,invoke)


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
