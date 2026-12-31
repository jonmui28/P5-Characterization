"""Seven paired finite-library search policies. The policy sees only paid history."""
import json, gzip, hashlib, itertools, math, os
from pathlib import Path

import numpy as np

ARMS=('C','B','S','J','B_shift','S_shift','J_shift')
PRICES=('bundle','extra')
REPEATS=2
STARTS=20
BUDGET=30
NOISE=.05


def distances(x,y):
    return np.sqrt(np.sum((x[:,None,:]-y[None,:,:])**2,axis=-1))


def kernel(x):
    d=distances(x,x)
    lengths=d[np.triu_indices(len(x),1)]
    length=float(np.median(lengths[lengths>0]))
    if not (length>0):
        raise ValueError('missing scale')
    r=math.sqrt(3)*d/length
    return (1+r)*np.exp(-r)


def standard(values):
    a=np.array(values,float)
    if not len(a):
        return 0.,1.
    scale=a.std(axis=0)
    return a.mean(axis=0),np.where(scale>0,scale,1.)


def predict(k,ids,candidates,y,scale=1.):
    """Composition GP marginal with latent variance."""
    if not len(ids):
        return np.zeros(len(candidates)),np.full(len(candidates),math.sqrt(scale))
    a=scale*k[np.ix_(ids,ids)]+NOISE**2*np.eye(len(ids))
    cross=scale*k[np.ix_(ids,candidates)]
    sol=np.linalg.solve(a,cross)
    return y@sol,np.sqrt(np.maximum(0,scale-(sol*cross).sum(axis=0)))


def output_gp(k,ids,xs,y,z):
    """Condition on the observed cells only, including newly committed transport."""
    inputs=np.column_stack((y,z))
    paired=inputs[np.isfinite(inputs).all(axis=1)]
    cov=np.eye(inputs.shape[1])
    if len(paired)>=3:
        cov=(cov+np.cov(paired.T,ddof=1))/2
    rows,cols=np.nonzero(np.isfinite(inputs))
    if not len(rows):
        return predict(k,[],xs,[])
    chosen=ids[rows]
    gram=k[np.ix_(chosen,chosen)]*cov[np.ix_(cols,cols)]
    c=k[np.ix_(chosen,xs)]*cov[cols,:1]
    w=np.linalg.solve(gram+NOISE**2*np.eye(len(rows)),c)
    pred=inputs[rows,cols]@w
    return pred,np.sqrt(np.maximum(0,cov[0,0]-np.sum(w*c,axis=0)))


def initialize(z):
    if len(z)<2:
        return None
    d=distances(z,z)
    if d.max()<=0:
        return None
    centers=z[list(np.unravel_index(int(d.argmax()),d.shape))]
    for j in range(100):
        group=distances(z,centers).argmin(axis=1)
        if len(np.unique(group))!=2:
            return None
        updated=np.array([z[group==i].mean(0)for i in (0,1)])
        if np.array_equal(centers,updated):
            return centers
        centers=updated
    raise RuntimeError('Clustering did not converge')


def normalized(trace):
    if trace is None:
        return None
    z=np.asarray(trace,dtype=float)
    if z.ndim!=1 or not np.isfinite(z).all():
        return None
    z=z-z.min()
    length=np.linalg.norm(z)
    return z/length if length>0 else None


def derange(ids,start,block):
    if len(ids)<2:
        return []
    rng=np.random.Generator(np.random.PCG64(61000+100*start+block))
    while True:
        linked=rng.permutation(ids)
        if np.all(linked!=ids):
            return linked.tolist()


class Service:
    """Sealed evaluator. Current history passes out via return values only."""
    def __init__(self,value,profiles,repeats,arm,price,start):
        self.y,self.xrd,self.repeats=value,profiles,repeats
        self.start,self.arm=start,arm
        self.requests=arm!='C'
        self.shift=arm.endswith('_shift')
        self.price=2 if price=='extra' and self.requests else 1
        self.paid=[]
        self.blocks=[]
        self.credits=0
        self.pending=[]
        self.returned=set()
        self.masked=[]

    def purchase(self,i):
        if i in self.paid or self.credits+self.price>BUDGET-REPEATS:
            raise ValueError('bad selection')
        self.credits+=self.price
        self.paid.append(i)
        released={}
        if self.requests:
            self.pending.append(i)
            if len(self.paid)==8 or (len(self.paid)>8 and len(self.pending)==2):
                cohort=sorted(self.pending)
                profiles={site:normalized(self.xrd[site]) for site in cohort}
                ids=sorted(site for site in cohort if profiles[site] is not None)
                self.pending=[]
                if len(ids)<2:
                    donors=[]
                    self.masked.extend(ids)
                else:
                    donors=derange(ids,self.start,len(self.blocks)) if self.shift else ids
                    if self.shift:
                        assert not any(j==k for j,k in zip(ids,donors))
                    assert sorted(donors)==ids
                    assert set(ids).isdisjoint(self.returned)
                    self.returned.update(ids)
                    released={i:profiles[d].copy() for i,d in zip(ids,donors)}
                self.blocks.append([cohort,ids,donors])
        return float(self.y[i]),released

    def close(self,nominees):
        assert len(self.paid)*self.price==28 and self.credits==28 and not self.pending
        assert len(set(nominees))==len(nominees)<=2 and set(nominees)<=set(self.paid)
        if self.repeats is None:
            return []
        self.credits+=len(nominees)
        return [float(self.repeats[i]) for i in nominees]


class Policy:
    def __init__(self,arm,k):
        self.k=k
        self.boundary=arm[0] in 'BJ'
        self.shared=arm[0] in 'SJ'
        self.y={}
        self.features={}
        self.centers=None
        self.basis=None
        self.mean=0.
        self.sd=1.

    def update(self,site,value,releases):
        if site in self.y:
            raise ValueError('Duplicate update')
        self.y[site]=value
        if len(self.y)==8:
            self.mean,self.sd=standard([y for y in self.y.values()if math.isfinite(y)])
            if len(releases)>=2:
                data=np.stack(list(releases.values()))
                self.center=data.mean(0)
                _,sigma,basis=np.linalg.svd(data-self.center,full_matrices=False)
                rank=min(2,int(np.sum(sigma>np.finfo(float).eps*max(data.shape)*sigma[0])))
                if rank:
                    self.basis=basis[:rank].copy()
                    for b in self.basis:
                        if b[abs(b).argmax()]<0:
                            b*=-1
                    scores=(data-self.center)@self.basis.T
                    self.loc,self.width=standard(scores)
                    self.centers=initialize((scores-self.loc)/self.width)
        for idx,profile in releases.items():
            if idx in self.features or idx not in self.y:
                raise RuntimeError('wrong timing')
            if self.basis is not None:
                self.features[idx]=((profile-self.center)@self.basis.T-self.loc)/self.width

    def choose(self):
        ids=np.array(list(self.y),int)
        xs=np.flatnonzero(~np.isin(np.arange(len(self.k)),ids))
        y=(np.array(list(self.y.values()))-self.mean)/self.sd
        mask=np.isfinite(y)
        plain,noise=predict(self.k,ids[mask],xs,y[mask])
        mu,sd=plain,noise
        bonus=np.zeros(len(xs))
        aux_mu=aux_sd=None
        if self.basis is not None:
            paid=np.array(sorted(self.features),int)
            scores=np.stack([self.features[j] for j in paid])
            if self.boundary and self.centers is not None:
                labels=2*distances(scores,self.centers).argmin(axis=1)-1
                center,dev=predict(self.k,paid,xs,labels)
                prob=np.array([.5*math.erfc(-a/(math.sqrt(2)*max(b,1e-14))) for a,b in zip(center,dev)])
                bonus=4*prob*(1-prob)
            if self.shared:
                z=np.array([self.features.get(i,np.full(scores.shape[1],np.nan)) for i in ids])
                mu,sd=output_gp(self.k,ids,xs,y,z)
                complete=y[mask & np.isfinite(z).all(axis=1)]
                variance=1 if len(complete)<3 else .5*(np.var(complete,ddof=1)+1)
                aux_mu,aux_sd=predict(self.k,ids[mask],xs,y[mask],variance)
        values=mu+sd+bonus
        assert np.isfinite(values).all()
        rank=int(values.argmax())
        best=int(xs[rank])
        diagnostics=dict(site=best,mu=float(mu[rank]*self.sd+self.mean),sd=float(sd[rank]*self.sd),
                         bonus=float(bonus[rank]),plain=int(xs[(plain+noise).argmax()]),
                         available=len(self.features),changed_from_base=best!=int(xs[(plain+noise).argmax()]))
        if aux_mu is not None:
            diagnostics.update(no_cov=int(xs[(aux_mu+aux_sd+bonus).argmax()]),
                               cov_switch=best!=int(xs[(aux_mu+aux_sd+bonus).argmax()]),
                               mu_shift=float((mu[rank]-aux_mu[rank])*self.sd),
                               sd_shift=float((sd[rank]-aux_sd[rank])*self.sd))
        return best,diagnostics,np.column_stack([xs,mu*self.sd+self.mean,sd*self.sd,bonus,values,
                   (aux_mu+aux_sd+bonus) if aux_mu is not None else np.full(len(xs),np.nan),plain+noise])


def replay(data,writer=None):
    x,y,spec,repeat=data
    assert len(x)==len(y)==len(spec)>=28 and np.allclose(x.sum(axis=1),1)
    k=kernel(x)
    for slot in range(1,STARTS+1):
        starts=np.random.Generator(np.random.PCG64(51000+slot)).choice(len(x),8,replace=False).tolist()
        for price,arm in itertools.product(PRICES,ARMS):
            custodian=Service(y,spec,repeat,arm,price,slot)
            policy=Policy(arm,k.copy())
            decisions=[]
            for i in range(28//custodian.price):
                if i<8:
                    site=starts[i]
                    note=dict(site=site)
                else:
                    site,note,ranking=policy.choose()
                    if writer is not None:
                        writer(slot,price,arm,i,ranking)
                value,released=custodian.purchase(site)
                policy.update(site,value,released)
                note.update(count=custodian.credits,delivered=len(released),valid=bool(np.isfinite(value)))
                decisions.append(note)
            valid=sorted((j for j,t in policy.y.items() if np.isfinite(t)),key=lambda j:(-policy.y[j],j))
            nominees=valid[:2]
            initial=policy.y[valid[0]] if valid else None
            confirms=custodian.close(nominees)
            verified=[r for r in confirms if np.isfinite(r)]
            yield dict(start=slot,price=price,arm=arm,best_initial=initial,nominees=nominees,
                       best_repeat=max(verified)if verified else None,
                       state=('first_reading_only'if repeat is None else ('confirmed' if verified else 'unconfirmed')),
                       spent=custodian.credits,reserved=30-custodian.credits, blocks=custodian.blocks,
                       actions=decisions,profile_failures=custodian.masked)


def evaluate(archives):
    all_arms=[]
    with gzip.open('ranks.bin.gz','wb',compresslevel=3) as out:
        for name,pack in sorted(archives.items()):
            def save(slot,price,arm,i,arr):
                header=dict(library=name,start=slot,price=price,arm=arm,index=i,shape=list(arr.shape))
                out.write((json.dumps(header,sort_keys=True)+'\n').encode())
                out.write(np.asarray(arr,dtype='<f8').tobytes())
            for run in replay(pack,save):
                run['library']=name
                all_arms.append(run)
            print(name,len(all_arms),flush=True)
    with gzip.open('histories.json.gz','wt',encoding='utf8') as f:
        json.dump(all_arms,f,allow_nan=False)
    return all_arms


if __name__=='__main__':
    os.environ['OPENBLAS_NUM_THREADS']='1'
    with np.load('locked.npz',allow_pickle=False) as a:
        libraries={n:tuple(a[n+'_'+field] for field in ('x','y','spec'))+(None,)
                   for n in a['libraries'].tolist()}
    evaluate(libraries)
