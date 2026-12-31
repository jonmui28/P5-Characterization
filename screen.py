"""V3 documentary feasibility screen. Never query an outcome endpoint."""
from plan import home,read,main


def screen(invoke):
    records=home/'records'
    reviews=sorted(records.glob('review-*.json'))
    n=len(reviews)
    if not n or read(reviews[-1])['result']['verdict'] not in ('ready','accept','approved'):
        raise ValueError('Unresolved methodological questions')
    study=read(records/f'design-{n}.json')['result']
    docs=read(home/'metadata.json')
    audit=dict(schema_version=1,source='replay',
        question='Does this public HTEM lead satisfy either tier of the v3 experimental protocol on the evidence provided? Give the most informative label-blind next check. Separately assess readiness of the synthetic arm. Mark unknown coverage honestly.',
        remaining_measurements=0,context=dict(scope='An initial documentation search, not a complete repository census. Stay with supplied public evidence. Do not claim a specific library has been selected. No fitting, records, property values, trial outcomes, synthetic realizations, calibration or independent auditor attestations supplied. Do not modify the design or propose a different target.'),
        evidence=[
            dict(id='plan',kind='initial',details=dict(rules=study['controls'][:4],endpoint=study['primary_metric'],
                                                       stop=study['stopping_rule'])),
            dict(id='synthesis',kind='diagnostic',details=dict(spec=study['controls'][13:15])),
            dict(id='source',kind='diagnostic',details=read(home/'discovery.json')),
            dict(id='client',kind='diagnostic',details=docs)],
        actions=[])
    prev=review=None
    for turn in range(1,4):
        prev=invoke('source-analysis-'+str(turn),'results_analyst',
                    dict(snapshot=audit,previous_analysis=prev,previous_review=review))
        review=invoke('source-review-'+str(turn),'results_analysis_reviewer',dict(snapshot=audit,analysis=prev))
        if review['verdict']=='accept':
            return turn
        if review['verdict']!='revise':
            break
    raise ValueError('Data screen review unresolved')


if __name__=='__main__':
    main('screen')
