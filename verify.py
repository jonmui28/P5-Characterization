"""Offline P5 checks. --receipts locally rebuilds the normalized inputs without any agent calls."""
import argparse
from pathlib import Path
import json
import hashlib

home=Path(__file__).resolve().parent
folder=home/'records'
accepted=('ready','accept','approved')


def digest(obj):
    data=json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def require(value,what):
    if not value:
        raise ValueError(what)


def local_check():
    import plan
    mr=plan.mr
    require(read(plan.cache/'v3.lock.json')==read(home/'roles.lock.json'),'caller lock')
    seen=[]
    with mr.locked_agents(plan.cache/'v3.lock.json') as lock:
        def replay(name,role,payload):
            record=read(folder/(name+'.json'))
            local=read(plan.cache/(name+'.json'))
            meta=mr.load_role(role).metadata
            frozen=mr.SCHEMAS[meta.input_schema].model_validate(payload).model_dump(mode='json')
            require(record['role']==role and local['input']==payload and
                    record['result']==local['output'],name)
            require(record['provenance']['input_sha256']==digest(frozen),name)
            require(record['provenance']['agent_lock_sha256']==lock,name)
            mr.SCHEMAS[meta.output_schema].model_validate(record['result'])
            seen.append(name)
            return record['result']
        # This callback is deliberately incapable of invoking a provider.
        plan.run('design',replay)
        plan.run('screen',replay)
        plan.run('eligibility',replay)
        plan.run('results',replay)
        import scale_stage
        scale_stage.execute('scale',replay)
        scale_stage.execute('custody',replay)
        import public_scope
        public_scope.scope(replay)
        import synthetic_stage
        synthetic_stage.campaign('maps',replay)
        synthetic_stage.campaign('mechanism',replay)
        import replication_stage
        # The initial three rounds deliberately stopped for missing precedent.
        try:
            replication_stage.campaign('fresh',replay)
        except SystemExit as exc:
            require(str(exc)=='Unresolved synthetic plan','unexpected replay stop')
        else:
            raise ValueError('amendment history missing')
        replication_stage.campaign('amend',replay)
        if (home/'replication/evidence.json').is_file():
            replication_stage.campaign('transfer',replay)
        import gates_stage
        for trial in range(1,6):
            gates_stage.campaign('gate'+str(trial),replay)
            gates_stage.campaign('learn'+str(trial),replay)
        import sealed_check
        sealed_check.dispatch('clearance',replay)
        import measured_stage
        for stage in ('archive4','elig4','real4'):
            measured_stage.campaign(stage,replay)
        import cameo_stage
        for stage in ('cmap','ccheck','clift','cscore'):
            cameo_stage.campaign(stage,replay)
        import handoff_stage
        for stage in ('hplan','hscore'):
            handoff_stage.campaign(stage,replay)
    require(set(seen)=={p.stem for p in folder.glob('*.json')},'incomplete replay')


def verify():
    roles=read(home/'roles.lock.json')['roles']
    seen=set()
    locks=set()

    def receive(name,role):
        row=read(folder/(name+'.json'))
        trace=row['provenance']
        require(row['role']==role and trace['status']=='valid',name)
        require(trace['role_sha256']==roles[role]['role_sha256'],name)
        require(trace['model']==roles[role]['model'],name)
        require(trace['web_search']=='disabled','context drift')
        require(digest(row['result'])==trace['output_sha256'],'changed '+name)
        seen.add(name)
        locks.add(trace['agent_lock_sha256'])
        return row['result']

    receive('intake','research_intake')
    refs=receive('reading','literature_researcher')
    allowed=read(home/'sources.json')['documents']
    require(len(allowed)==2 and {d['url']for d in allowed}=={d['url']for d in refs['sources']},
            'paper coverage')
    receive('archive-search','literature_researcher')
    receive('scale-intake','research_intake')
    receive('public-intake','research_intake')
    receive('maps-intake','research_intake')
    receive('fresh-intake','research_intake')
    receive('gates-intake','research_intake')
    receive('archive4-intake','research_intake')
    receive('cmap-intake','research_intake')
    receive('hplan-intake','research_intake')
    from budget_checks import audit
    audit()
    for lead,author,reviewer in [('','experimental_designer','plan_reviewer'),
                                 ('scale-','experimental_designer','plan_reviewer'),
                                 ('public-','experimental_designer','plan_reviewer'),
                                 ('custody-','results_analyst','results_analysis_reviewer'),
                                 ('eligibility-','results_analyst','results_analysis_reviewer'),
                                 ('results-','results_analyst','results_analysis_reviewer'),
                                 ('source-','results_analyst','results_analysis_reviewer'),
                                 ('maps-','experimental_designer','plan_reviewer'),
                                 ('mechanism-','results_analyst','results_analysis_reviewer'),
                                 ('fresh-','experimental_designer','plan_reviewer'),
                                 ('amend-','experimental_designer','plan_reviewer'),
                                 ('transfer-','results_analyst','results_analysis_reviewer'),
                                 ('gate1-','experimental_designer','plan_reviewer'),
                                 ('learn1-','results_analyst','results_analysis_reviewer'),
                                 ('gate2-','experimental_designer','plan_reviewer'),
                                 ('learn2-','results_analyst','results_analysis_reviewer'),
                                 ('gate3-','experimental_designer','plan_reviewer'),
                                 ('learn3-','results_analyst','results_analysis_reviewer'),
                                 ('gate4-','experimental_designer','plan_reviewer'),
                                 ('learn4-','results_analyst','results_analysis_reviewer'),
                                 ('gate5-','experimental_designer','plan_reviewer'),
                                 ('learn5-','results_analyst','results_analysis_reviewer'),
                                 ('hplan-','experimental_designer','plan_reviewer'),
                                 ('cmap-','experimental_designer','plan_reviewer'),
                                 ('archive4-','experimental_designer','plan_reviewer'),
                                 ('elig4-','results_analyst','results_analysis_reviewer'),
                                 ('ccheck-','results_analyst','results_analysis_reviewer'),
                                 ('clift-','results_analyst','results_analysis_reviewer'),
                                 ('hscore-','results_analyst','results_analysis_reviewer'),
                                 ('cscore-','results_analyst','results_analysis_reviewer'),
                                 ('real4-','results_analyst','results_analysis_reviewer'),
                                 ('clearance-','results_analyst','results_analysis_reviewer')]:
        rounds=sorted(folder.glob(lead+'review-*.json'))
        require(1<=len(rounds)<=3,'missing review')
        for i in range(1,len(rounds)+1):
            tag=lead+('design-' if author=='experimental_designer' else 'analysis-')+str(i)
            result=receive(tag,author)
            if author=='experimental_designer':
                require(result['measurement_budget']=={'scale-':4480,'archive4-':20480,'cmap-':2560,'hplan-':1280,'maps-':22400,'fresh-':115200,'amend-':115200,**{f'gate{n}-':51200 if n==5 else 25600 for n in range(1,6)}}.get(lead,0),'unexpected prospective budget')
            verdict=receive(lead+'review-'+str(i),reviewer)['verdict']
            if lead=='fresh-':
                require(len(rounds)==3 and verdict=='revise','amendment lineage '+tag)
            else:
                require(verdict in accepted if i==len(rounds) else verdict=='revise','unresolved '+tag)
    require(seen=={p.stem for p in folder.glob('*.json')},'extra calls')
    require(len(locks)==1,'agent changes')
    print(len(seen),'locked role calls verified. Original replay preserved. Five gate designs and their reviewed history confirmed. Public measurements and separate synthetic scope and composition-only tariff verified.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--receipts',action='store_true')
    args=p.parse_args()
    verify()
    if args.receipts:
        local_check()
        print('All role inputs reconstructed without model calls.')
