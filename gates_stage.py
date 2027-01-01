"""Locked v3 handoffs on the explicitly allowed synthetic P5 mechanism study."""
from plan import home,read,mr,run
from pilot import assess
from copy import deepcopy
import sys

request=read(home/'gated/brief.json')


def design(invoke,num):
    brief=deepcopy(invoke('gates-intake','research_intake',request))
    docs=invoke('reading','literature_researcher',read(home/'sources.json'))
    brief['question']=request['question']
    brief['constraints']=list(dict.fromkeys(request['constraints']+brief['constraints']))
    methods=[request['context'],
        'This is search design under a sealed simulator. Use the policies and operative rule in the brief. All proposals use the same public inputs. The two supplied paper summaries are background only. A fixed designer can adapt from evidence.']
    prior=review=None
    prefix=f'gate{num}-'
    brief['constraints']+=[f'Design round {num} only. Return one literal PICK control. Exactly '+str(51200 if num==5 else 25600)+' offline attempts. No generation before lock and independent review.',
        str(read(home/'gated'/str(num)/'history.json'))]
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
    if stage[0:4]=='gate':
        return design(invoke,int(stage[4:]))
    if stage.startswith('learn'):
        num=int(stage[-1])
        return assess(invoke,stage,
            'Analyze this synthetic P5 round under the frozen rules. Test your prospective forecast against paired uncertainty, harm, choice changes and ties. Explain the mechanism, what failed, and the most informative next change for the remaining rounds. Four exploratory designs then one exact holdout replication. State uncertainty, no laboratory claim. At five give final judgment and remaining risks.',
            dict(protocol=request,**read(home/'gated'/str(num)/'evidence.json')))
    return run(stage,invoke)


if __name__=='__main__':
    import plan
    plan.run=campaign
    plan.main(sys.argv[1])
