"""Readback-verified aggregate runs only; histories and receipts are separate."""
from pathlib import Path
import json
import sys
from generate import check,sha
from research_factory.study_tracking import publish_study

D=Path(__file__).resolve().parent
P=D.parent
read=lambda p:json.loads(p.read_bytes())


def project(h):
    data=read(h/'summary.json')
    stamp=read(h/'receipt.json')
    for f,expected in stamp['outputs'].items():
        check(sha(h/f)==expected,'changed '+f)
    check(sha(h/'seal.json')==stamp['seal']==data['custody']['seal'],'lock')
    results=dict(synthetic=1,discovery=int(h.name!='5'),sites=231,budget=32,round=int(h.name))
    for k in ('attempts','campaigns','libraries','adaptive','profiles'):
        results[k]=int(data['custody'][k])
    params=data['selection']
    results.update(model_joint=int(params['model']=='J'),absolute_loss=int(params['loss']=='MAE'),
                   minimum_predictions=params['warm'],margin=params['margin'],
                   window=24 if params['window']=='all'else int(params['window']))
    for name in data['custody']['families']:
        for arm,stats in data[name]['arms'].items():
            for k,v in stats.items():
                results['.'.join((name,arm,k))]=float(v)
        for pair,stats in data[name]['pairs'].items():
            stem=name+'.'+pair.replace('-','_minus_')+'.'
            for k,value in stats.items():
                if k=='bounds':
                    for field,v in zip(('low99','low95','high95','high99'),value,strict=True):
                        results[stem+field]=float(v)
                else:
                    results[stem+k]=float(value)
    return results


def log(n):
    h=D/str(n)
    stats=project(h)
    receipt=publish_study(P/'.local'/'tracking','P5-Characterization','adaptive-synthetic-gate-'+str(n)+'-v1',stats)
    check(receipt['verified'] and receipt['metrics']==len(stats),'remote readback')
    safe={k:receipt[k]for k in ('experiment','series','run','metrics','sha256','verified')}
    (h/'tracking.json').write_bytes((json.dumps(safe,indent=2)+'\n').encode())
    print(n,safe['experiment'],safe['metrics'],safe['verified'],flush=True)


if __name__=='__main__':
    for i in range(1,6):
        check((D/str(i)/'receipt.json').is_file(),'unfinished trial')
        log(i)