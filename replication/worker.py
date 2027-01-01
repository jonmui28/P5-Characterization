"""Locust search. Each new proposal sees only its own paid readings and released profiles."""
from pathlib import Path
import gzip
import json
import numpy as np
import experiment as old
from account import CompositionAccount
from generate import MAPS, ARMS, STARTS, LIBRARIES, BUDGET, TOTAL, check, draw, starts, fingerprint, sha

H=Path(__file__).resolve().parent



def variance_state(policy):
    ids=np.asarray(list(policy.y))
    y=(np.asarray(list(policy.y.values()))-policy.mean)/policy.sd
    paid=[i for i,site in enumerate(ids) if site in policy.features]
    data=np.column_stack((y[paid],np.stack([policy.features[ids[i]] for i in paid])))
    matrix=np.eye(data.shape[1])
    if len(paid)>=3:
        matrix=(matrix+np.cov(data.T,ddof=1))/2
    muted=matrix.copy()
    muted[0,1:]=0
    muted[1:,0]=0
    check(np.array_equal(matrix[1:,1:],muted[1:,1:]) and
          matrix[0,0]==muted[0,0] and not muted[0,1:].any() and
          not muted[1:,0].any(),'covariance mask')
    check(np.isfinite(matrix).all() and np.linalg.eigvalsh(matrix).min()>0,'covariance fit')
    return matrix,muted


def test_boundary(policy,eligible):
    import math
    if policy.centers is None:
        return np.zeros(len(eligible))
    paid=np.array(sorted(policy.features))
    features=np.stack([policy.features[i] for i in paid])
    labels=2*old.distances(features,policy.centers).argmin(axis=1)-1
    forecast,error=old.predict(policy.k,paid,eligible,labels)
    chance=np.array([.5*math.erfc(-a/(math.sqrt(2)*max(s,1e-14)))
                     for a,s in zip(forecast,error)])
    return 4*chance*(1-chance)

def select(policy,arm,state):
    # Use the locked implementation's conditional and zero-cross-block predictions.
    # The latter retains the fitted target marginal and identical boundary bonus.
    best,info,candidates=policy.choose()
    eligible=np.setdiff1d(np.arange(231),list(policy.y))
    check(np.array_equal(candidates[:,0],eligible),'eligible')
    index=int(candidates[:,4].argmax())
    check(int(eligible[index])==best,'proposal')
    shared=arm in ('S','J','R','RB','S_shift','J_shift')
    marginal=None
    if shared:
        ids=np.array(list(policy.y))
        y=(np.asarray(list(policy.y.values()))-policy.mean)/policy.sd
        used=np.array([i in policy.features for i in ids])
        check(used.sum()==8+2*((len(ids)-8)//2),'release cutoff')
        _,zero=state if state is not None else variance_state(policy)
        marginal=float(zero[0,0])
        check(np.isclose(marginal,(1+np.var(y[used],ddof=1))/2),'released variance')
        if arm=='RB':
            check(np.allclose(test_boundary(policy,eligible),candidates[:,3],atol=1e-12),'bonus drift')
        if arm=='R':
            check(not np.any(candidates[:,3]),'R bonus')
        mu,sd=old.predict(policy.k,ids,eligible,y,marginal)
        # Check both scalar posterior moments against a separate target-block solve.
        # The two discarded cross-blocks are zero. No score values enter this solve.
        if arm in ('R','RB'):
            train=policy.k[np.ix_(ids,ids)]*marginal+old.NOISE**2*np.eye(len(ids))
            cross=policy.k[np.ix_(ids,eligible)]*marginal
            chol=np.linalg.cholesky(train)
            weights=np.linalg.solve(chol,cross)
            analytic=np.linalg.solve(chol,y)@weights
            variance=marginal-np.sum(weights*weights,axis=0)
            check(np.allclose(analytic,mu,rtol=1e-8,atol=1e-8),'masked mean')
            check(np.allclose(variance,sd**2,rtol=1e-8,atol=1e-8),'masked variance')
        score=mu+sd+candidates[:,3]
        check(np.allclose(score,candidates[:,5],rtol=1e-10,atol=1e-10),'zero covariance')
        check(eligible[score.argmax()]==eligible[candidates[:,5].argmax()],'variance-only choice')
        if arm in ('R','RB'):
            # Recommit on this arm's history. No state is borrowed from S or J.
            index=int(score.argmax())
            best=int(eligible[index])
    return best,[best,len(policy.features),float(candidates[index,3]),marginal]


def search(first,profiles,k,arm,slot,initial):
    ledger=CompositionAccount()
    delegate={'R':'S','RB':'J'}.get(arm,arm)
    policy=old.Policy(delegate,k.copy())
    service=old.Service(first,profiles,None,arm,'bundle',slot)
    actions=[]
    matrices=[]
    state=None
    for t in range(BUDGET):
        prior=sorted(policy.features)
        if t<8:
            site=initial[t]
            info=[site,0,0,None]
        else:
            site,info=select(policy,arm,state)
        ledger.acquire(site,site)
        if arm!='C':
            ledger.characterize(site,site,('profile',))
        value,block=service.purchase(site)
        check(np.isfinite(value) and set(prior).isdisjoint(block),'release')
        policy.update(site,value,block)
        if arm in ('R','RB') and t>=7:
            state=variance_state(policy)
            matrices.append([t+1,len(policy.features),state[0].tolist(),state[1].tolist()])
        actions.append(info+[ledger.spent,len(block)])
        if t==7:
            if arm!='C':
                data=np.stack(list(block.values()))
                centered=data-data.mean(axis=0)
                singular=np.linalg.svd(centered,compute_uv=False)
                cutoff=singular[0]*max(centered.shape)*np.finfo(float).eps
                rank=min(2,int((singular>cutoff).sum()))
                check(rank==len(policy.basis)==2 and (np.diff(singular[:3])<-cutoff).all(),'audit PCA degeneracy')
                for axis in policy.basis:
                    check(axis[np.abs(axis).argmax()]>0,'basis orientation')
                z=np.stack(list(policy.features.values()))
                check(np.allclose(z.mean(0),0) and np.allclose(z.std(0),1),'start fit')
            basis=policy.basis.copy() if arm!='C' else None
            centers=policy.centers.copy() if policy.centers is not None else None
            scale=(float(policy.mean),float(policy.sd))
    check(ledger.closed() and service.credits==BUDGET and not service.pending,'budget')
    check(scale==(float(policy.mean),float(policy.sd)),'target drift')
    if arm!='C':
        check(np.array_equal(basis,policy.basis) and len(policy.features)==BUDGET,'basis')
        check((centers is None and policy.centers is None) or
              np.array_equal(centers,policy.centers),'clusters')
    top=sorted(policy.y,key=lambda i:(-policy.y[i],i))[:2]
    return dict(actions=actions,matrices=matrices,blocks=service.blocks,nominees=top)


def execute():
    old.BUDGET=BUDGET
    old.REPEATS=0
    lock=json.loads((H/'seal.json').read_bytes())
    for name,h in lock['scripts'].items():
        check(sha(H/name)==h,'changed input '+name)
    count=0
    fixtures=[]
    scalars=[]
    for j,name in enumerate(MAPS):
        with gzip.open(name+'.json.gz','wt',encoding='utf8',compresslevel=3)as out:
            for g in range(j*LIBRARIES,(j+1)*LIBRARIES):
                lib=draw(g)
                fixtures.append(fingerprint(lib))
                scalars.append(np.stack([lib['truth'],lib['initial'],lib['repeat']]))
                kernel=old.kernel(lib['sites'])
                for r in range(STARTS):
                    initial=starts(g,r)
                    for arm in ARMS:
                        result=search(lib['initial'],lib['profiles'],kernel,arm,1000+2*g+r,initial)
                        result.update(library=g,start=r,arm=arm)
                        out.write(json.dumps(result,allow_nan=False,default=lambda v:v.item())+'\n')
                        count+=1
        print(name,count,flush=True)
    check(count*BUDGET==TOTAL,'total')
    # Only the post-search scorer can read this second file. No repeat affects nominations.
    check(all((H/(name+'.json.gz')).exists()for name in MAPS),'incomplete paths')
    np.save(H/'vault.npy',np.stack(scalars),allow_pickle=False)
    hashes={name:sha(H/(name+'.json.gz'))for name in MAPS}
    (H/'libraries.json').write_text(json.dumps(dict(kind='synthetic',fixture_hashes=fixtures,vault=sha(H/'vault.npy'),logs=hashes,
        numpy=np.__version__,runs=count,seal=sha(H/'seal.json'))),encoding='utf8')


if __name__=='__main__':
    execute()
