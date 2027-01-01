"""Synthetic executor. Policies receive a common kernel, then their paid data only."""
from pathlib import Path
import sys
import numpy as np
import gzip,hashlib,json,itertools
import experiment as old
from account import CompositionAccount

BUDGET=32
FAMILIES=('edge_link','edge_break','inside_link','inside_break','null')
H=Path(__file__).resolve().parent


def require(ok,why):
    if not ok:
        raise ValueError(why)


def rank(a):
    order=np.argsort(-a,kind='stable')
    result=np.empty(len(a),np.int16)
    result[order]=np.arange(1,len(a)+1)
    return result


def diagnostic(policy,selection,info,ranking):
    """All counterfactual decisions use the same purchased history at choice time."""
    candidates=ranking[:,0].astype(int)
    bonus=ranking[:,3]
    acq=ranking[:,4]
    z=np.array(list(policy.y),int)
    y=(np.asarray(list(policy.y.values()))-policy.mean)/policy.sd
    check=np.flatnonzero(~np.isin(np.arange(len(policy.k)),z))
    require(np.array_equal(candidates,check) and candidates[acq.argmax()]==selection,'eligibility')
    off=acq-bonus
    info.update(no_bonus=int(candidates[off.argmax()]),profile_ids=sorted(policy.features))
    if policy.boundary:
        if policy.centers is not None:
            paid=np.asarray(sorted(policy.features))
            labels=2*old.distances(np.stack([policy.features[i]for i in paid]),policy.centers).argmin(1)-1
            g,s=old.predict(policy.k,paid,candidates,labels)
            info['boundary_guess']=int(g[acq.argmax()]>0)
            info['probability']=float(.5*old.math.erfc(-g[acq.argmax()]/(old.math.sqrt(2)*max(s[acq.argmax()],1e-14))))
    if policy.shared and 'no_cov' in info:
        aux=ranking[:,5]
        matrix=np.stack([policy.features.get(i,np.full(len(policy.basis),np.nan))for i in z])
        pairs=np.column_stack([y,matrix])
        usable=pairs[np.isfinite(pairs).all(axis=1)]
        V=np.eye(matrix.shape[1]+1)
        if len(usable)>=3:
            V=.5*(V+np.cov(usable.T,ddof=1))
        base,var=old.predict(policy.k,z,candidates,y,V[0,0])
        require(np.allclose(base+var+bonus,aux,rtol=1e-9,atol=1e-9),'held variance')
        # Hold all marginals fixed and disable only the target-to-score covariance.
        offmatrix=V.copy()
        offmatrix[0,1:]=0
        offmatrix[1:,0]=0
        require(np.array_equal(offmatrix[1:,1:],V[1:,1:]),'score block')
        # With the off-diagonal blocks zero, conditioning reduces to the target-only block.
        nocov=base+var+bonus
        require(int(candidates[nocov.argmax()])==info['no_cov'],'zero covariance argmax')
        info.update(zero_base=int(candidates[(base+var).argmax()]),
                    target_variance=float(V[0,0]),fit_pairs=len(usable),covariance=V[0,1:].tolist())
        dm=ranking[:,1]-(base*policy.sd+policy.mean)
        ds=ranking[:,2]-var*policy.sd
        plain,spread=old.predict(policy.k,z,candidates,y)
        require(np.allclose(plain+spread,ranking[:,6]),'plain score')
        info['zero_base']=int(candidates[(aux-bonus).argmax()])
        # Ascending untried IDs are implicit. Store columns contiguously to compress.
        floats=np.stack([dm,ds,acq-aux,base,var,plain,spread,bonus]).astype('<f8')
        ranks=np.stack([rank(acq),rank(aux),rank(aux-bonus),rank(ranking[:,6]),rank(off)]).astype('u1')
        require(len(candidates)<256 and np.isfinite(floats).all(),'candidate data')
        return floats.tobytes()+ranks.tobytes()
    return None


def simulate(x,y,spectra,k,arm,slot,starts,rankfile):
    """A fresh state per trajectory. No phase signs, true functions or repeats in scope."""
    acquisition=CompositionAccount()
    worker=old.Policy(arm,k.copy())
    keeper=old.Service(y,spectra,None,arm,'bundle',slot)
    log=[]
    for i in range(BUDGET):
        if i<8:
            site=starts[i]
            note=dict(site=site)
        else:
            site,note,ranking=worker.choose()
            payload=diagnostic(worker,site,note,ranking)
            if payload is not None:
                rankfile.write(payload)
        acquisition.acquire(site,site)
        if arm!='C':
            acquisition.characterize(site,site,('profile',))
        value,block=keeper.purchase(site)
        require(np.isfinite(value),'invalid synthetic return')
        worker.update(site,value,block)
        note.update(credits=acquisition.spent,released=len(block))
        log.append(note)
        if i==7:
            basis0=worker.basis.copy() if worker.basis is not None else None
            centers0=worker.centers.copy() if worker.centers is not None else None
            frozen=[float(worker.mean),float(worker.sd)]
    require(acquisition.closed() and keeper.credits==32 and not keeper.pending,'ledger')
    if keeper.requests:
        require(np.array_equal(worker.basis,basis0),'basis drift')
        require((centers0 is None and worker.centers is None) or
                np.array_equal(worker.centers,centers0),'center drift')
    require([float(worker.mean),float(worker.sd)]==frozen,'target scale drift')
    candidates=sorted(worker.y,key=lambda i:(-worker.y[i],i))[:2]
    clusters={}
    if worker.centers is not None:
        clusters={str(t):int(old.distances(f[None,:],worker.centers).argmin())
                  for t,f in worker.features.items()}
    return dict(clusters=clusters,arm=arm,start=slot,actions=log,nominees=candidates,spent=acquisition.spent,
                blocks=keeper.blocks,failed_profiles=keeper.masked,scale=frozen,
                valid_features=len(worker.features))


def work():
    old.BUDGET=32
    old.REPEATS=0
    check=json.loads((H/'freeze.json').read_bytes())
    for name,value in check['worker'].items():
        require(hashlib.sha256((H/name).read_bytes()).hexdigest()==value,'worker input drift '+name)
    npz=H/'synthetic.npz'
    require(hashlib.sha256(npz.read_bytes()).hexdigest()==check['input_sha256'],'fixture drift')
    campaigns=[]
    with np.load(npz,allow_pickle=False)as vault:
        x=vault['composition']
        require(x.shape==(231,3)and list(vault['map_ids'])==list(FAMILIES),'roster')
        kernel=old.kernel(x)
        for j,library in enumerate(FAMILIES):
            for part in range(2):
                with gzip.open(library+str(part)+'.bin.gz','wb',compresslevel=2)as out:
                    for slot in range(1+10*part,11+10*part):
                        rng=np.random.Generator(np.random.PCG64(51000+slot))
                        seeds=rng.choice(231,8,replace=False).tolist()
                        for arm in old.ARMS:
                            row=simulate(x,vault['initial'][j],vault['profiles'],kernel,arm,slot,seeds,out)
                            row['library']=library
                            campaigns.append(row)
            print(library,len(campaigns),flush=True)
    require(len(campaigns)==700,'campaign count')
    # Freeze both nominees in every arm before any second readings become available.
    with gzip.open('paths.json.gz','wt',encoding='utf8',compresslevel=3)as dest:
        json.dump(campaigns,dest,sort_keys=True,allow_nan=False,default=lambda value:value.item())


if __name__=='__main__':
    work()
