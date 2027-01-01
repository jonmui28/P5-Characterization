"""Score sealed synthetic histories. Fail closed on a custody or score discrepancy."""
from pathlib import Path
import json, gzip, csv, itertools, shutil, sys, re, hashlib
from contextlib import ExitStack
import numpy as np
from generate import MAPS, make, sha

M=Path(__file__).resolve().parent
P=M.parent
sys.path.insert(0,str(P))
import experiment as policy

ARMS=policy.ARMS
D=P/'.local/maps'
read=lambda f:json.loads(f.read_bytes())


def save(name,value):
    (M/name).write_bytes((json.dumps(value,indent=2,allow_nan=False,default=lambda v:v.item())+'\n').encode())


def table(name,rows):
    with (M/name).open('w',encoding='utf8',newline='')as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def demand(ok,msg):
    if not ok:
        raise ValueError(msg)


def validate(out):
    reg=read(M/'registration.json')
    lock=read(M/'freeze.json')
    for f,h in reg['source'].items():
        demand(sha(P/f)==h,'input '+f)
    demand(sha(M/'registration.json')==lock['registration'] and
           sha(M/'synthetic.npz')==lock['input_sha256'],'sealed fixture')
    offline=out.name=='offline-validation'
    receipt=read(out/('offline.json' if offline else '_receipt.json'))
    hashes={f:sha(out/f)for f in reg['job']['outputs']}
    demand(receipt['outputs']==hashes,'output checksum')
    if offline:
        demand(all(sha(out/k)==h for k,h in lock['worker'].items()),'local script')
    with np.load(M/'synthetic.npz',allow_pickle=False)as files:
        data=make()
        for k,x in data.items():
            demand(np.array_equal(files[k],x) if x.dtype.kind!='f' else np.allclose(files[k],x,rtol=0,atol=1e-12),k)
    demand(str(data['kind'])=='synthetic' and list(data['map_ids'])==list(MAPS),'names')
    y=data['expectation']
    d=data['offset']
    h=data['linked']
    v=h[data['permutation']]
    demand(np.array_equal(np.sort(v),np.sort(h)) and np.allclose(y[4],10+2*v),'control')
    peaks=[]
    for i,m in enumerate([0,0,.25,.25,None]):
        ridge=np.zeros_like(d)if m is None else 5*np.exp(-((d-m)/.08)**2)
        demand(np.allclose(y[i],10+ridge+2*(h if i in (0,2) else v)),'recipe')
        best=int(y[i].argmax())
        peaks.append(dict(map=MAPS[i],site=best,peak_offset=d[best],transition_distance=abs(d[best]),
                          ridge_distance=None if m is None else float(abs(d[ridge.argmax()]))))
    demand(all(np.allclose(np.diff(data[k]-y,axis=0),0) for k in ('initial','repeat')),'pairing')
    meta=dict(kind='synthetic',backend='offline-validation' if offline else 'Locust Slurm',
              outputs=hashes,maxima=peaks,correlation_permuted_offset=np.corrcoef(v,d)[0,1],
              phase_ties=int(sum(d==0)),numpy_score=np.__version__)
    return data,meta


def diagnostics(file,a,ids,scale):
    eligible=np.setdiff1d(np.arange(231),ids)
    n=len(eligible)
    x=np.frombuffer(file.read(8*8*n),'<f8').reshape(8,n)
    ranks=np.frombuffer(file.read(5*n),'u1').reshape(5,n)
    dm,ds,delta,base,spread,plain,noise,bonus=x
    demand(np.isfinite(x).all() and np.allclose((dm+ds)/scale,delta,atol=1e-9),'delta')
    for row,key in zip(ranks,['site','no_cov','zero_base','plain','no_bonus']):
        demand(np.array_equal(np.sort(row),np.arange(1,n+1)) and eligible[row.argmin()]==a[key],'rank '+key)
    for r,score in zip(ranks,[delta+base+spread+bonus,base+spread+bonus,base+spread,plain+noise,delta+base+spread]):
        demand(np.max(np.diff(score[np.argsort(r)]))<=1e-9,'score ordering')
    demand(np.isclose(dm[ranks[0].argmin()],a['mu_shift']),'logged mean')
    return np.array([n,np.abs(dm).sum(),np.abs(ds).sum(),np.abs(delta).sum(),
        np.abs(base-plain).sum(),np.abs(spread-noise).sum(),np.abs(base+spread-plain-noise).sum(),
        np.count_nonzero(ranks[0]!=ranks[1]),np.count_nonzero(ranks[2]!=ranks[3])])


def audit(row,y,repeat,phase,h,perm,spectra,file):
    arm=row['arm']
    log=row['actions']
    ids=[a['site'] for a in log]
    slot=row['start']
    expected=np.random.Generator(np.random.PCG64(51000+slot)).choice(231,8,replace=False)
    demand(np.array_equal(ids[:8],expected) and len(set(ids))==len(ids)==row['spent']==32,'purchases')
    demand(min(ids)>=0 and max(ids)<231 and not row['failed_profiles'],'failed site')
    start=y[ids[:8]]
    demand(np.allclose(row['scale'],[start.mean(),start.std()]),'scaling')
    paid=[]
    checks=np.zeros(9)
    blocks=iter(row['blocks'])
    for t,a in enumerate(log):
        if t>=8:
            demand(a['profile_ids']==sorted(paid) and a['available']==len(paid),'profile timing')
            demand(np.isfinite([a['mu'],a['sd'],a['bonus']]).all(),'prediction')
            if arm[0] in 'SJ':
                demand(a['fit_pairs']==len(paid),'covariance timing')
                checks+=diagnostics(file,a,ids[:t],row['scale'][1])
        demand(a['credits']==t+1,'tariff')
        fresh=0
        if arm!='C' and t>=7 and t%2:
            fresh=8 if t==7 else 2
            batch=sorted(ids[t+1-fresh:t+1])
            donors=policy.derange(batch,slot,(t-7)//2)if arm.endswith('_shift')else batch
            demand(next(blocks)==[batch,batch,donors] and sorted(donors)==batch,'assignment')
            paid.extend(batch)
        demand(a['released']==fresh,'release')
    demand(next(blocks,None)is None and row['valid_features']==len(paid),'blocks')
    top=sorted(ids,key=lambda t:(-y[t],t))[:2]
    demand(top==row['nominees'] and len(set(top))==2,'nominations')
    stats=dict(library=row['library'],start=slot,arm=arm,spent=len(ids),profiles=len(paid),
        start_max=max(start),first=max(y[ids]),gain=max(y[ids])-max(start),
        second=max(repeat[top]),assumed_noise=.05,actual_noise=.2/start.std(),
        prediction_mae=np.mean([abs(a['mu']-y[a['site']])for a in log[8:]]),
        plain_changes=sum(a['site']!=a['plain']for a in log[8:]),
        bonus_changes=sum(a['site']!=a['no_bonus']for a in log[8:]),
        cov_changes=sum(a['site']!=a['no_cov'] for a in log[8:] if 'no_cov'in a),
        scaling_changes=sum(a['zero_base']!=a['plain']for a in log[8:] if 'no_cov'in a),
        mean_abs_cov=None,phase_n=0,phase_correct=0,prospective_correct=0,
        broken_pc1=None,broken_pc2=None,orientation_flip=None)
    for i,t in enumerate(top,1):
        stats.update({f'id{i}':t,f'first{i}':y[t],f'repeat{i}':repeat[t],f'drift{i}':repeat[t]-y[t]})
    if arm!='C':
        traces=np.stack([policy.normalized(spectra[t])for t in sorted(ids[:8])])
        _,sigma,basis=np.linalg.svd(traces-traces.mean(0),full_matrices=False)
        demand(sigma[1]>np.finfo(float).eps*max(traces.shape)*sigma[0] and
               not np.isclose(sigma[0],sigma[1]) and not np.isclose(sigma[1],sigma[2]),'basis tie')
        for pc,b in enumerate(basis[:2],1):
            if b[np.abs(b).argmax()]<0:
                b*=-1
            scores=(spectra-traces.mean(0))@b
            stats['broken_pc'+str(pc)]=np.corrcoef(h[perm],scores)[0,1]
    if arm[0] in 'SJ':
        stats['mean_abs_cov']=np.abs([a['covariance']for a in log[8:]]).mean()
    if arm[0] in 'BJ':
        cls=np.array([row['clusters'][str(t)]for t in ids])
        flip=int(sum(cls[:8]!=phase[ids[:8]])>4)
        stats.update(orientation_flip=flip,phase_n=24,phase_correct=int(sum((cls[8:]^flip)==phase[ids[8:]])),
                     prospective_correct=sum((a['boundary_guess']^flip)==phase[a['site']]for a in log[8:]))
    return stats,checks


def signed(diff,draws):
    wins=int(sum(diff>0))
    losses=int(sum(diff<0))
    lo,hi=np.percentile(diff[draws].mean(axis=1),[2.5,97.5])
    return dict(mean=diff.mean(),low=lo,high=hi,wins=wins,ties=len(diff)-wins-losses,losses=losses,
        mean_loss=-diff[diff<0].mean()if losses else None,worst_loss=max(0.,-diff.min()),
        **{'slot'+str(i+1):x for i,x in enumerate(diff)})

def report(out):
    data,meta=validate(out)
    paths=json.loads(gzip.decompress((out/'paths.json.gz').read_bytes()))
    demand(len(paths)==700,'count')
    summaries=[]
    paired=[]
    effects=[]
    overlap=[]
    details=[]
    matrix={}
    shared={}
    draws=np.random.Generator(np.random.PCG64(81032)).integers(0,20,size=(10000,20))
    for j,name in enumerate(MAPS):
        y=data['initial'][j]
        scores={}
        by_arm={a:[]for a in ARMS}
        with ExitStack()as files:
            logs=[files.enter_context(gzip.open(out/(name+str(i)+'.bin.gz'),'rb'))for i in range(2)]
            for slot in range(1,21):
                choices={}
                for i,arm in enumerate(ARMS):
                    row=paths[140*j+7*(slot-1)+i]
                    demand((name,slot,arm)==(row['library'],row['start'],row['arm']),'pair')
                    stats,test=audit(row,y,data['repeat'][j],data['phase'],data['linked'],
                                     data['permutation'],data['profiles'],logs[(slot-1)//10])
                    details.append(stats)
                    by_arm[arm].append(stats)
                    choices[arm]=row['actions']
                    if test[0]:
                        shared.setdefault((name,arm),np.zeros(9))[:]+=test
                for a,b in itertools.combinations(ARMS,2):
                    ids=lambda arm:[m['site']for m in choices[arm]]
                    errors=lambda arm:{m['site']:abs(m['mu']-y[m['site']])for m in choices[arm][8:]}
                    left,right=errors(a),errors(b)
                    both=sorted(left.keys()&right.keys())
                    overlap.append(dict(library=name,start=slot,contrast=b+'-'+a,
                        intersection=len(set(ids(a))&set(ids(b))),different=sum(i!=k for i,k in zip(ids(a),ids(b))),
                        common=len(both),prior_mae=np.mean([left[t]for t in both])if both else None,
                        later_mae=np.mean([right[t]for t in both])if both else None,
                        first_path=' '.join(map(str,ids(a))),second_path=' '.join(map(str,ids(b)))))
            demand(all(f.read(1)==b'' for f in logs),'extra ranks')
        for arm,rows in by_arm.items():
            avg=lambda field:float(np.mean([r[field] for r in rows]))
            summary=dict(library=name,arm=arm,first=avg('first'),gain=avg('gain'),second=avg('second'),
                         mae=avg('prediction_mae'),choices=480,changed=round(20*avg('plain_changes')),
                         covariance=round(20*avg('cov_changes')),rescale=round(20*avg('scaling_changes')),
                         boundary=round(20*avg('bonus_changes')),later_n=round(20*avg('phase_n')),
                         phase_hits=round(20*avg('phase_correct')),forecast_hits=round(20*avg('prospective_correct')),
                         mean_abs_cov=None if arm[0]not in 'SJ'else avg('mean_abs_cov'))
            summaries.append(summary)
            for endpoint in ('first','second'):
                scores[arm,endpoint]=np.array([r[endpoint]for r in rows])
        for endpoint in ('first','second'):
            u={a:scores[a,endpoint]for a in ARMS}
            c,b,s,joint,*disrupted=ARMS
            diffs={later+'-'+early:u[later]-u[early]for early,later in itertools.combinations(ARMS,2)}
            diffs.update({a+'-'+d:u[a]-u[d]for a,d in zip(ARMS[1:4],disrupted)})
            diffs['interaction']=u[joint]-u[b]-u[s]+u[c]
            for key,x in diffs.items():
                matrix[name,endpoint,key]=x
                paired.append(dict(library=name,endpoint=endpoint,contrast=key,**signed(x,draws)))
    for i,k,keys in [(0,1,['S-C','J-B']),(2,3,['S-C','J-B']),(0,2,['B-C','J-S']),(1,3,['B-C','J-S'])]:
        for endpoint,key in itertools.product(('first','second'),keys):
            diff=matrix[MAPS[i],endpoint,key]-matrix[MAPS[k],endpoint,key]
            effects.append(dict(positive=MAPS[i],negative=MAPS[k],endpoint=endpoint,contrast=key,**signed(diff,draws)))
    channels=[]
    for (name,arm),a in shared.items():
        channels.append(dict(library=name,arm=arm,candidates=int(a[0]),**dict(zip(
            ['abs_mean_shift','abs_sd_shift','abs_score_shift','zero_C_mean','zero_C_sd','zero_C_score',
            'cov_rank_change_fraction','scale_rank_change_fraction'],a[1:]/a[0]))))
    demand(sum(r['spent']for r in details)==22400 and sum(r['profiles']for r in details)==19200,'budget')
    demand(sum(r['candidates']for r in channels)==2030400,'diagnostics count')
    for name,rows in [('policies',summaries),('histories',details),('pairs',paired),('effects',effects),
                      ('overlap',overlap),('candidates',channels)]:
        table(name+'.csv',rows)
    meta.update(campaigns=len(paths),purchases=22400,profiles=19200,secondary=1400,
                noise_range=[min(r['actual_noise']for r in details),max(r['actual_noise']for r in details)])
    save('audit.json',meta)
    shutil.copyfile(out/'paths.json.gz',M/'paths.json.gz')
    evidence=dict(custody=meta.copy(),rules=dict(scope='Five synthetic fixtures only. 231 recipes each. One fixed noise draw across 20 matched starts, 8 common initial sites then 24 adaptive selections per policy. Compare within maps. Bootstrap for starts only.',
        metrics='first=max initial, second=best independent reread of two nominees. Units simulated S/cm. Intervals from 10000 draws. No equivalence margin. No measured inputs.',
        keys='C composition, B boundary, S shared, J joint, shift deranges profiles at release. Each arm has 480 adaptive steps/map. Covariance switches hold bonus fixed. Rescale switches compare disabled bonus-free with ordinary C on same history.',
        phase='Orientation from starts. Later profile agreement and pre-acquisition phase forecasts are distinct. MAE on different choices is descriptive only.'))
    del evidence['custody']['outputs']
    cut=lambda r:{k:round(float(v),6) if isinstance(v,(np.floating,float)) else v for k,v in r.items()if not k.startswith('slot')}
    for name in MAPS:
        evidence[name]=dict(policies=[cut(r)for r in summaries if r['library']==name],
            contrasts=[cut(r)for r in paired if r['library']==name and (r['contrast']=='J-C' or
                r['endpoint']=='first'and (r['contrast']in ['S-C','B-C','J-B','J-S','interaction']or '_shift'in r['contrast'].split('-')[-1] and '_shift'not in r['contrast'].split('-')[0] and r['contrast'][0]==r['contrast'].split('-')[1][0]))])
    evidence['differences']=dict(paired=[cut(r)for r in effects if r['endpoint']=='first'])
    save('evidence.json',evidence)
    for r in paired:
        if r['contrast']=='J-C':
            print(r['library'],r['endpoint'],*[round(float(r[k]),5)for k in ('mean','low','high','wins','ties','losses')])


if __name__=='__main__':
    report(Path(sys.argv[1]).resolve()if len(sys.argv)>1 else D/'offline-validation')
