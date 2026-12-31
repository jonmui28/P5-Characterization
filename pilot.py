"""V3 live public-source search, locked replay audit and results reviews."""
from plan import home, read, main
import sys
from pathlib import Path


def packet(tag):
    return read(home/'records'/(tag+'.json'))['result']


def assess(invoke,name,question,items):
    snapshot=dict(schema_version=1,source='replay',question=question,
        remaining_measurements=0,context=dict(
            scope='Only supplied evidence. Do not fetch external records or add training examples. Roles and design frozen. This is a retrospective, non-laboratory study. Distinguish archival first-read searches, confirmed repeats and simulations. Identify limitations, avoid declaring unobserved effects and condition claims on actual starts. Source and label files never go to a search policy.',
            authorization='The user explicitly requested a database search and experiments. Paid calls are retrospective scores on a sealed finite dataset, not instructions for physical work. Any evidence shortfall must carry forward.'),
        evidence=[dict(id=k,kind='diagnostic',details=v) for k,v in items.items()],actions=[])
    prior=review=None
    for i in range(1,4):
        prior=invoke(f'{name}-analysis-{i}','results_analyst',
                     dict(snapshot=snapshot,previous_analysis=prior,previous_review=review))
        review=invoke(f'{name}-review-{i}','results_analysis_reviewer',
                      dict(snapshot=snapshot,analysis=prior))
        if review['verdict']=='accept':
            return i
        if review['verdict']!='revise':
            break
    raise SystemExit('Unresolved reviewer decision')


def pilot(stage,invoke):
    design=packet('design-2')
    rules=design['controls']
    if stage=='eligibility':
        docs=invoke('archive-search','literature_researcher',read(home/'archive-search.json'))
        question=('Screen real experimental data for P5. Which sources warrant followup? Audit the two actual candidates without performance. Which tier if any is supported? If the full protocol cannot be certified, identify exactly what narrower, exploratory, fixed-archive initial-only replay is defensible. What claims must be withheld? Identify implementation checks before replay. A verdict on sufficiency cannot authorize a measurement.')
        return assess(invoke,stage,question,dict(
            plan=dict(rules=rules[:4]+rules[10:13],metric=design['primary_metric']),
            search=docs,receipt=read(home/'screening.json'),
            custodian=dict(method='First IDs from a single public instrument archive. Linked sample ID and position and fixed library acquisition ID. XRF composition values in percent normalized by row sum. xrf_elements axes interpreted according to the declared library order. Both projected libraries have distinct locations, electrical attempts, raw scans, unique recipe vectors, nonconstant diffraction and uniform recorded processing temperature per film. The service has one conductivity field per sample. No certification of same-site repeat attempts. Logs of failures outside this archive unknown. Counts inspected before targeting any result. No scientific comparison observed. Treat nominal pressures, calibration, temperature and precise footprint as limits on external interpretation.',
                           candidate_tier='secondary single-reading replay under database convention only. A pilot can test decision behavior on a fixed archive; it cannot substitute for missing confirmation or verified physical calibration. Do not change the goal, ranking, costs or trial schedule. Absence of an archival measurement cannot imply a failed experiment.')))
    if stage=='results':
        dossier=read(home/'outcomes'/'packet.json')
        return assess(invoke,stage,
            'Assess the P5 campaign, including matched controls and prices. Did linked diffraction improve what was found? When did the measured input actually change choices? Give a falsifiable next step tied to what happened. Keep confirmation and initial tiers separate. Never substitute theoretical success for a missing measurement.',
            dict(plan=dict(design=rules[4:17],primary=design['primary_metric']),**dossier))
    raise ValueError(stage)


if __name__=='__main__':
    main(sys.argv[1])
