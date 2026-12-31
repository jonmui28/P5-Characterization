"""Run pinned v3 planning roles on a clean public brief. Never load experiment libraries."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from research_factory import model_roles as mr

home = Path(__file__).resolve().parent
packets = home/'records'
cache = home/'.local'


def read(p):
    return json.loads(p.read_bytes())


def write(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('xb') as f:
        f.write((json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def freeze():
    cache.mkdir(exist_ok=True)
    installed = cache/'v3.lock.json'
    published = home/'roles.lock.json'
    if not installed.exists():
        if published.exists():
            write(installed,read(published))
        else:
            mr.freeze_agents(installed)
    if not published.exists():
        write(published,read(installed))
    if read(published)!=read(installed):
        raise ValueError('Role bundle differs')
    return installed


def run(stage,invoke):
    if stage in ('eligibility','results'):
        from pilot import pilot
        return pilot(stage,invoke)
    if stage=='screen':
        from screen import screen
        return screen(invoke)
    goal=read(home/'goal.json')
    if stage=='intake':
        return invoke('intake','research_intake',goal)
    if stage=='reading':
        return invoke('reading','literature_researcher',read(home/'sources.json'))
    brief=copy.deepcopy(invoke('intake','research_intake',goal))
    refs=invoke('reading','literature_researcher',read(home/'sources.json'))
    if not refs['sources']:
        raise ValueError('Review requires literature')
    brief['question']=goal['question']
    brief['constraints']=list(dict.fromkeys(goal['constraints']+brief['constraints']))
    methods=[goal['context']]+read(home/'capabilities.json')
    prior=decision=None
    for j in range(1,4):
        revision=None
        if decision is not None:
            schema=mr.SCHEMAS[mr.load_role('experimental_designer').metadata.input_schema].model_json_schema()
            keys,=[list(obj['properties']) for name,obj in schema['$defs'].items()
                   if 'Revision' in name or 'Correction' in name]
            first,second=keys
            revision={first:prior,second:decision}
        prior=invoke(f'design-{j}','experimental_designer',
                     dict(brief=brief,available_methods=methods,revision=revision,literature=refs))
        if prior['measurement_budget']!=0:
            raise ValueError('Design stage has no trial grant')
        packet=copy.deepcopy(brief)
        packet['constraints']+=methods
        decision=invoke(f'review-{j}','plan_reviewer',
                        dict(brief=packet,design=prior,previous_review=decision,literature=refs))
        if decision['verdict'] in ('ready','approved','accept'):
            return j
        if decision['verdict']!='revise':
            break
    raise RuntimeError('The design has unresolved issues')


def main(stage):
    with mr.locked_agents(freeze()) as lock:
        def invoke(tag,role,payload):
            file=packets/f'{tag}.json'
            spec=mr.load_role(role).metadata
            clean=mr.SCHEMAS[spec.input_schema].model_validate(payload).model_dump(mode='json')
            if file.exists():
                record=read(file)
                receipt=record['provenance']
                if (record['role']!=role or receipt['agent_lock_sha256']!=lock
                    or receipt['input_sha256']!=digest(clean)
                    or receipt['output_sha256']!=digest(record['result'])):
                    raise ValueError('Changed study packet '+tag)
                return record['result']
            trace={}
            result=mr.invoke_role(role,payload,trace)
            safe={k:v for k,v in trace.items() if k in (
                'agent_lock_sha256','role_sha256','input_sha256','output_sha256',
                'web_search','model','prompt_sha256','status')}
            if (safe['agent_lock_sha256']!=lock or safe['status']!='valid'
                or safe['input_sha256']!=digest(clean) or safe['output_sha256']!=digest(result)):
                raise ValueError('Role or packet drift '+tag)
            if role!='literature_researcher' and safe['web_search']!='disabled':
                raise ValueError('Unexpected web context')
            write(cache/f'{tag}.json',dict(input=payload,output=result))
            write(file,dict(role=role,provenance=safe,result=result))
            print(role,tag,safe['status'],result.get('verdict',''),flush=True)
            return result
        run(stage,invoke)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('intake','reading','design','screen'))
    main(parser.parse_args().stage)
