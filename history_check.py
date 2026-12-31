"""Post-score falsification and transfer audit, separate from the locked endpoint."""
from analyze import base,check,digest,read,table,versions,arms,rates,rank_read,wrap_json
import collections
import itertools
import numpy as np
import json,gzip


def investigate():
    results=base/'outcomes'
    archive=base/'.local/run'
    run,=archive.glob('locust-*')
    note=read(results/'custody.json')
    for name,key in note['outputs'].items():
        check(digest(run/name)==key,'raw collection')
    check(digest(archive/'locked.npz')==read(base/'execution.json')['inputs']['locked.npz'],'evaluator')
    paid=json.load(gzip.open(run/'histories.json.gz'))
    errors,starts=[],{}
    max_score_error=0
    acquisition_count=0
    with np.load(archive/'locked.npz') as vault, gzip.open(run/'ranks.bin.gz') as f:
        matrices=rank_read(f)
        for campaign in paid:
            library,method,fee,index=[campaign[k]for k in ['library','arm','price','start']]
            y=vault[library+'_y']
            steps=campaign['actions']
            ordered=[s['site'] for s in steps]
            target=y[ordered]
            avg=target[:8].mean()
            sigma=target[:8].std()or 1
            new=np.maximum.accumulate(target)
            switches=[]
            current=0
            off_loss=[]
            on_loss=[]
            for k,action in enumerate(steps[8:],8):
                tag,r=next(matrices)
                check(tag['library']==library and tag['arm']==method and tag['index']==k,'event order')
                queried=action['site']
                j,=np.flatnonzero(r[:,0]==queried)
                check(abs(r[j,1]-action['mu'])<1e-10 and abs(r[j,2]-action['sd'])<1e-10,'prediction receipt')
                check(abs(r[j,3]-action['bonus'])<1e-10,'bonus receipt')
                check(np.allclose(r[:,4], (r[:,1]-avg+r[:,2])/sigma+r[:,3],rtol=1e-8,atol=1e-9),'ordering')
                acquisition_count+=1
                if method.startswith(('S','J')) and 'no_cov' in action:
                    chosen=int(r[np.argmax(r[:,5]),0])
                    predicted_zero=(r[j,5]-r[j,3])*sigma+avg-(action['sd']-action['sd_shift'])
                    check(abs(predicted_zero-(action['mu']-action['mu_shift']))<1e-9,'held marginal')
                    if chosen!=queried:
                        switches.append(k+1)
                    on_loss.append(abs(action['mu']-target[k]))
                    off_loss.append(abs(predicted_zero-target[k]))
                    current+=int(chosen!=queried and new[k]>new[k-1])
            starts[library,fee,index,method]=new[-1]
            if off_loss:
                errors.append(dict(library=library,price=fee,arm=method,start=index,paid_events=len(on_loss),
                    switched=len(switches),switch_improved_incumbent=current,
                    last_improvement_at_switch=int(int(np.argmax(new)+1)in switches),
                    paid_mae=float(np.mean(on_loss)),zero_cov_paid_mae=float(np.mean(off_loss)),
                    switch_orders='/'.join(map(str,switches))))
        check(f.read()==b'','unfinished replay')
    table(results/'same-history.csv',errors)
    summary=[]
    for name,fee,method in itertools.product(versions,rates,['S','J','S_shift','J_shift']):
        group=[z for z in errors if z['library']==name and z['price']==fee and z['arm']==method]
        check(len(group)==20,'diagnostic count')
        wins=[r for r in group if starts[name,fee,r['start'],method]>starts[name,fee,r['start'],'C']]
        summary.append(dict(library=name,price=fee,arm=method,decisions=sum(a['paid_events'] for a in group),
            changed=sum(a['switched']for a in group),changed_and_improved=sum(a['switch_improved_incumbent']for a in group),
            wins=len(wins),wins_having_switch_on_top_site=sum(a['last_improvement_at_switch']for a in wins),
            mean_paid_MAE=float(np.mean([s['paid_mae']for s in group])),
            mean_zero_cross_MAE=float(np.mean([s['zero_cov_paid_mae']for s in group]))))
    table(results/'mechanisms.csv',summary)
    print('rank rows',acquisition_count)
    for f in summary:
        if f['arm']in ('S','J') and f['price']=='bundle':
            print(f['library'],f['arm'],f['changed'],f['changed_and_improved'],f['wins'],f['wins_having_switch_on_top_site'])


if __name__=='__main__':
    investigate()
