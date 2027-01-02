"""Independent v3 review of the fresh public P5 archival grant."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'measured/brief.json')


def design(invoke):
    brief=deepcopy(invoke('archive4-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    methods=[request['context'],
        'Archive experiment.py: composition GP C only. Sharp phase-uncertainty bonus B. S shared GP. J combines boundary bonus and shared property GP. Shift arms transfer profiles on purchased IDs by derangement in each block. G uses own composition UCB unless shared model has a sustained strictly lower prequential MAE on prior paid adaptive readings as specified. Models consume actual paid spectra with no private arrays. Use the brief for maximum allocation and endpoints.']
    prior=review=None
    prefix='archive4-'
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
    if stage=='archive4':
        return design(invoke)
    if stage=='elig4':
        return assess(invoke,stage,
            'Act as v3 evidence custodian. Which of these four public measurement frames, if any, is reproducible for this narrow retrospective test? Resolve each separately after inspecting provenance, conditions, join evidence, price and objective definitions. Explicitly scope current holds and do not call acceptance a blanket clearance. No policy results exist. Include a single control in findings claim per system exactly ELIGIBLE <key> or HOLD <key>, using index key, no punctuation or markdown. Provide operative reasons elsewhere. Treat published-zero-event statuses as missing. No more data calls.',
            dict(protocol=request,**read(home/'measured/custody.json')))
    if stage=='real4':
        return assess(invoke,stage,
            'Interpret the completed retrospective first record comparisons and forecasts. Did measured structure improve low-budget search? Check coverage, arbitrary failures, plateaus and mechanism vs composition and profile shifts. Separate archive scores from confirmation, independent units from repeated starts, gate transfer from factory capability, case observations from pooled results. Explain which steps should change, no new work or data.',
            dict(protocol=request,**read(home/'measured/evidence.json')))
    return run(stage,invoke)


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
