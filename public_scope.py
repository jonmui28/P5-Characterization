"""P5 public-records-only amendment. No measurement or optimization entry point."""
import copy
from plan import read,home,mr


def scope(invoke):
    directive=read(home/'scale/public-only.json')
    intake=copy.deepcopy(invoke('public-intake','research_intake',directive))
    intake['question']=directive['question']
    intake['constraints']=list(dict.fromkeys(directive['constraints']+intake['constraints']))
    references=invoke('archive-search','literature_researcher',read(home/'archive-search.json'))
    index=read(home/'scale/inventory.json')
    current=read(home/'records/scale-design-2.json')['result']
    original=read(home/'records/design-2.json')['result']
    inventory=[{k:v for k,v in g.items() if k!='accessions'}
               for g in index['custodian_checks']]
    knowledge=[directive['context'],
               'Researcher rule has precedence over every earlier prospective recommendation. No property values, spectra or previous scores supplied. Documentary evidence, not permissions.',
               'Previous documentary screen: 2 archived libraries, 44 sites each with nominal sample, composition, diffraction and initial transport joins. Repeats without a verified independent same-site event schedule. Pilot feasibility only. First-reading calculations possible in its recorded cohort, primary independently confirmed comparison unavailable.',
               'Outcome-blind larger inventory '+str(inventory),
               'Nominal candidate Ba-Cu-S has four distinct per-position temperature values. Interpretation, protocol, precision and eligibility are unresolved. Composition rounding is a sensitivity analysis. Neither reserve has a verified mapping. Every source must be publicly auditable. Do not assume the primary or reserves are enabled.',
               'Existing cost lock '+str(read(home/'scale/composition-price.json')),
               'Prior proposed archive interventions, no prospective authorization: '+str(original['controls'][13:16]),
               'Earlier preflight and numeric rules subject to the new directive:']+current['controls'][:14]
    draft=verdict=None
    for i in range(1,4):
        patch=None
        if verdict is not None:
            schema=mr.SCHEMAS[mr.load_role('experimental_designer').metadata.input_schema].model_json_schema()
            pair,=[list(obj['properties'])for tag,obj in schema['$defs'].items()
                   if 'Revision' in tag or 'Correction' in tag]
            x,y=pair
            patch={x:draft,y:verdict}
        draft=invoke(f'public-design-{i}','experimental_designer',
                     dict(brief=intake,available_methods=knowledge,revision=patch,literature=references))
        if draft['measurement_budget']!=0:
            raise ValueError('No evaluation authority')
        shared=copy.deepcopy(intake)
        shared['constraints']+=knowledge
        verdict=invoke(f'public-review-{i}','plan_reviewer',
                       dict(brief=shared,design=draft,previous_review=verdict,literature=references))
        if verdict['verdict'] in ('ready','accept','approved'):
            return
        if verdict['verdict']!='revise':
            break
    raise ValueError('Outstanding scientific review')


if __name__=='__main__':
    import plan
    plan.run=lambda stage,invoke:scope(invoke)
    plan.main('public-only')
