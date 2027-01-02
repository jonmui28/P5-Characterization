"""Locust numerical archive replay. Site responses and profiles are custodian-only."""
import csv
import gzip
import itertools
import json
import math
from hashlib import sha256
from pathlib import Path

import numpy as np
import experiment as gp
from account import CompositionAccount

ROOT=Path(__file__).resolve().parent
ARMS=(*gp.ARMS,'G')
START=8
LIMIT=32
R=20


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def emit(file,data):
    file.write_bytes((json.dumps(data,indent=2,sort_keys=True,allow_nan=False,default=lambda z:z.item())+'\n').encode())


def csvout(file,items):
    with file.open('w',encoding='utf8',newline='')as out:
        writer=csv.DictWriter(out,list(items[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)


def start_sites(n,slot):
    return np.random.Generator(np.random.PCG64(51000+slot)).choice(n,8,replace=False).tolist()


def choose(model,arm,loss):
    proposed,diagnostics,rows=model.choose()
    paid=np.asarray(list(model.y),dtype=int)
    candidates=np.setdiff1d(np.arange(len(model.k)),paid)
    require(np.array_equal(candidates,rows[:,0]) and proposed==candidates[rows[:,4].argmax()],'candidate leak')
    values=(np.array(list(model.y.values()))-model.mean)/model.sd
    live=np.isfinite(values)
    plain,sd=gp.predict(model.k,paid[live],candidates,values[live])
    require(np.allclose(rows[:,6],plain+sd),'composition channel')
    site0=int(candidates[(plain+sd).argmax()])
    active=arm!='G' or len(loss)>=6 and np.mean(loss,axis=0)[1]<np.mean(loss,axis=0)[0]
    site=int(proposed) if active else site0
    pos=np.searchsorted(candidates,site)
    baseline=float(model.mean+model.sd*plain[pos])
    alternative=float(rows[pos,1])
    no_cov=int(candidates[rows[:,5].argmax()]) if np.isfinite(rows[:,5]).all()else None
    return site,dict(composition=site0,proposal=int(proposed),plain=baseline,alternative=alternative,
        enabled=bool(active),score=float(rows[pos,4]),bonus=float(rows[pos,3]),no_cov=no_cov,
        charged_variance_switch=bool(no_cov is not None and no_cov!=site0),
        spectrum_switch=bool(no_cov is not None and no_cov!=proposed))


def search(y,xrd,k,arm,slot,seed):
    tariff=CompositionAccount()
    role='S' if arm=='G'else arm
    store=gp.Service(y,xrd if arm!='C' else None,None,role,'bundle',slot)
    policy=gp.Policy(role,k.copy())
    losses=[]
    history=[]
    for t in range(32):
        if t<START:
            site=seed[t]
            choice=None
        else:
            site,choice=choose(policy,arm,losses)
        tariff.acquire(site,site)
        if arm!='C':
            tariff.characterize(site,site,('profile',))
        before=sorted(policy.features)
        value,block=store.purchase(site)
        require(site not in policy.y and set(block).isdisjoint(before),'ownership')
        require(set(block).issubset(set(policy.y)|{site}),'leak')
        if choice is not None and math.isfinite(value):
            losses.append([abs(value-choice['plain']),abs(value-choice['alternative'])])
        policy.update(site,value,block)
        history.append(dict(site=site,visible=before,release=sorted(block),price=tariff.spent,valid=math.isfinite(value),
                            action=choice))
        if t==7:
            start_mean,start_scale=float(policy.mean),float(policy.sd)
            basis=None if policy.basis is None else policy.basis.copy()
            centers=None if policy.centers is None else policy.centers.copy()
    require(tariff.closed() and store.credits==32 and not store.pending and len(store.paid)==32,'charge')
    require(float(policy.mean)==start_mean and float(policy.sd)==start_scale,'target scaling')
    require(np.array_equal(policy.basis,basis)and np.array_equal(policy.centers,centers),'fit drift')
    valid=sorted([i for i in policy.y if math.isfinite(policy.y[i])],key=lambda z:(-policy.y[z],z))
    return dict(arm=arm,slot=slot,history=history,blocks=store.blocks,nominees=valid[:2],
                initial_scale=[start_mean,start_scale])


def audit(path,data):
    arm=path['arm']
    slot=path['slot']
    first=data['value']
    selected=[]
    visible=[]
    blocks=iter(path['blocks'])
    histories=[]
    moved=changes=switches=ablation=0
    seeded=start_sites(len(first),slot)
    for t,event in enumerate(path['history']):
        site=event['site']
        action=event['action']
        require(site not in selected and 0<=site<len(first) and t+1==event['price'],'attempt')
        require(event['visible']==sorted(visible),'information mask')
        require(event['valid']==np.isfinite(first[site]),'response mask')
        if t<8:
            require(site==seeded[t]and action is None,'start')
        else:
            enabled=arm!='G' or (len(histories)>=6 and sum(p[0]for p in histories)>sum(p[1]for p in histories))
            # Resolve only machine-level reduction-order equality via worker arithmetic.
            if arm=='G' and len(histories)>=6:
                a,b=np.array(histories).mean(0)
                enabled=bool(b<a)
            require(enabled==action['enabled'],'forecast clock')
            base,aux=action['composition'],action['proposal']
            require(base not in selected and aux not in selected and site==(aux if enabled else base),'site')
            if arm=='C':
                require(site==base and not visible and action['bonus']==0,'C drift')
            if event['valid']:
                histories.append([abs(first[site]-action[k])for k in ('plain','alternative')])
            moved+=int(site!=base)
            changes+=int(enabled)
            switches+=int(action['spectrum_switch'])
            ablation+=int(action['charged_variance_switch'])
        selected.append(site)
        received=[]
        if arm!='C' and t>=7 and t%2:
            cohort=sorted(selected[-(8 if t==7 else 2):])
            donors=gp.derange(cohort,slot,(t-7)//2) if arm.endswith('_shift') else cohort
            require(next(blocks)==[cohort,cohort,donors]and sorted(donors)==cohort,'donor membership')
            require(not arm.endswith('_shift')or all(u!=v for u,v in zip(donors,cohort)),'shift')
            received=cohort
            visible+=cohort
        require(event['release']==received,'release block')
    require(len(set(selected))==len(selected)==32 and next(blocks,None)is None,'ledger audit')
    eligible=sorted([i for i in selected if np.isfinite(first[i])],key=lambda i:(-first[i],i))
    require(eligible[:2]==path['nominees'],'sealed recommendations')
    end=len(histories)
    errors=np.asarray(histories).mean(0) if end else [None,None]
    return selected,dict(valid_predictions=end,mae_plain=errors[0],mae_shared=errors[1],
        aligned_enabled=changes,direct_changes=moved,covariance_changes=switches,retained_variance_changes=ablation)


def best(values,ids):
    valid=[i for i in ids if np.isfinite(values[i])]
    return max((values[k]for k in valid),default=None)


def delta(a,b):
    return None if a is None or b is None else float(a-b)


def score(data,plans,family,idx):
    y=data['value']
    native=data['record']
    secondary=data['secondary']
    require(len(plans)==R*len(ARMS),'missing trajectory')
    rows=[]
    for r in range(1,21):
        slot=10000+100*idx+r
        for arm in ARMS:
            path=plans[slot,arm]
            ids,values=audit(path,data)
            q=best(y,ids)
            s=best(y,ids[:8])
            top=path['nominees']
            second=best(secondary,ids)
            signed=float(native[top[0]])if top else None
            base=plans[slot,'C']['history']
            row=dict(library=family,start=r,slot=slot,arm=arm,attempts=len(ids),profiles=0 if arm=='C'else 32,
                failed=sum(not np.isfinite(y[i])for i in ids),initial=s,best=q,native=signed,improvement=delta(q,s),
                registered_site=int(data['ids'][top[0]])if top else None,nomination_ties=int(sum(y[ids]==q)) if q is not None else 0,
                observed_ceiling=best(y,range(len(y))),median_score=second,
                changed_steps=sum(ids[j]!=base[j]['site']for j in range(8,32)),unique_sites_vs_C=len(set(ids)-set(t['site']for t in base)),
                **values)
            rows.append(row)
    optimum=best(y,range(len(y)))
    require(optimum is not None,'no valid archive score')
    for row in rows:
        row.update(available_gap=delta(optimum,row['best']),headroom=delta(optimum,row['initial']),
                   reached=int(row['best']==optimum)if row['best']is not None else None,
                   entire_tie_count=int(sum(y==optimum)))
    return rows


def paired_intervals(z,draws):
    vals=np.array(z,dtype=float)
    keep=np.isfinite(vals)
    if not keep.any():
        return dict(defined=0,undefined=len(vals),mean=None,bounds=[None,None],empty=len(draws),wins=0,ties=0,losses=0)
    obs=vals[keep]
    counts=keep[draws].sum(axis=1)
    samples=np.where(keep,vals,0)[draws].sum(axis=1)
    use=counts>0
    stats=np.percentile(samples[use]/counts[use],[2.5,97.5]).tolist()if use.any()else [None,None]
    return dict(defined=len(obs),undefined=int((~keep).sum()),mean=float(obs.mean()),bounds=stats,empty=int((~use).sum()),
        wins=int(sum(obs>0)),ties=int(sum(obs==0)),losses=int(sum(obs<0)))


def describe(rows,key,j):
    draws=np.random.Generator(np.random.PCG64(830000+j)).integers(0,20,size=(10000,20))
    grouped={arm:[q for q in rows if q['arm']==arm]for arm in ARMS}
    summary={}
    contrasts={}
    for arm,policy in grouped.items():
        require([r['start']for r in policy]==list(range(1,21)),'paired keys')
        summary[arm]={}
        for name in ('initial','best','failed','improvement','reached','valid_predictions','mae_plain','mae_shared','aligned_enabled','direct_changes','covariance_changes','retained_variance_changes','changed_steps','unique_sites_vs_C','available_gap','headroom','median_score'):
            raw=[float(s[name])for s in policy if s[name]is not None]
            summary[arm][name]=float(np.mean(raw))if raw else None
    for ref,arm in itertools.combinations(ARMS,2):
        if ref.endswith('_shift')and not arm.endswith('_shift'):
            arm,ref=ref,arm
        diff=[delta(a['best'],b['best'])for a,b in zip(grouped[arm],grouped[ref])]
        aux=[delta(a['median_score'],b['median_score'])for a,b in zip(grouped[arm],grouped[ref])]
        tie=[a['reached'] for a,b in zip(grouped[arm],grouped[ref])if a['best']==b['best']and a['best']is not None]
        metrics=paired_intervals(diff,draws)
        metrics['slots']=diff
        metrics['both_at_observed_best']=int(sum(tie))
        metrics['both_short']=len(tie)-int(sum(tie))
        if j==0:
            metrics['median']=paired_intervals(aux,draws)
        contrasts[arm+'-'+ref]=metrics
    require(len(contrasts)==28 and len(summary)==8,'contrasts')
    return dict(library=key,index=j,arms=summary,comparisons=contrasts,counts=dict(n=len(rows),
        observed_best=rows[0]['observed_ceiling'],available_max_ties=rows[0]['entire_tie_count'],
        n_sites=rows[0]['roster'],eligible_target=rows[0]['valid_labels']))


def main():
    gp.BUDGET=32
    gp.REPEATS=0
    plan=json.loads((ROOT/'lock.json').read_bytes())
    for name,value in plan['files'].items():
        require(sha(ROOT/name)==value,'lock '+name)
    require(ARMS==('C','B','S','J','B_shift','S_shift','J_shift','G'),'policy order')
    all_scores=[]
    summary={}
    sealed={}
    libraries=[]
    for item in plan['frames']:
        j=item['index']
        require(0<=j<4,'frame')
        with np.load(ROOT/item['job_file'],allow_pickle=False)as data:
            lib={k:data[k]for k in data.files}
        features=lib['fractions']
        require(len(features)==item['sites_retained'] and np.isfinite(features).all()and np.min(features)>=0,'recipe')
        require(np.all(np.diff(lib['ids'])>0)and np.allclose(features.sum(axis=1),1),'roster')
        require(np.isfinite(lib['profile']).all()and np.all(np.ptp(lib['profile'],axis=1)>0),'quality')
        k=gp.kernel(features)
        policies={}
        for r in range(1,R+1):
            slot=10000+100*j+r
            starts=start_sites(len(features),slot)
            for arm in ARMS:
                result=search(lib['value'],lib['profile'],k,arm,slot,starts)
                result.update(library=item['key'],index=j,start=r)
                policies[slot,arm]=result
        sealed[j]=policies
        libraries.append((item,lib))
        print('sealed',j,len(policies),flush=True)
    with gzip.open('purchases.json.gz','wt',encoding='utf8',compresslevel=3)as dest:
        for item,lib in libraries:
            for row in sealed[item['index']].values():
                dest.write(json.dumps(row,default=lambda v:v.item(),allow_nan=False)+'\n')
    # No adaptive policy calls below. The custodian can now compute regret on all observed sites.
    for item,lib in libraries:
        j,key=item['index'],item['key']
        stats=score(lib,sealed[j],key,j)
        for row in stats:
            row.update(roster=len(lib['value']),valid_labels=int(np.isfinite(lib['value']).sum()))
        entry=describe(stats,key,j)
        summary[key]=entry
        all_scores.extend(stats)
    require(sum(r['attempts']for r in all_scores)==plan['attempts']<=20480,'maximum')
    csvout(ROOT/'trajectories.csv',all_scores)
    emit(ROOT/'effects.json',dict(custody=dict(kind='public measured',attempts=plan['attempts'],
        trajectories=len(all_scores),matched=20,units=32,starts=8,adaptive=24,profiles=32*len(all_scores)*7//8,
        inputs=sha(ROOT/'lock.json'),traces=sha(ROOT/'purchases.json.gz'),first=sha(ROOT/'trajectories.csv')),
        comparisons=summary))


if __name__=='__main__':
    main()
