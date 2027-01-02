"""Paired CAMEO transfer, using released measurements only during selection."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, maximum_flow
from scipy.spatial.distance import cdist
from account import CompositionAccount

ROOT=Path(__file__).resolve().parent


def require(test,key):
    if not test:
        raise ValueError(key)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def graph(distances):
    n=len(distances)

    edges=np.zeros_like(distances,dtype=bool)
    # Limit degree with the union of each site's ten nearest neighbors.
    ids=np.argsort(distances,axis=1,kind='stable')[:,1:11]
    near=np.zeros_like(edges)
    near[np.arange(n)[:,None],ids]=True
    np.fill_diagonal(near,False)
    return (near|near.T).astype(float)


def spectral(gram):
    n=len(gram)
    k=min(5,n)
    w=np.exp(-0.5*(1-gram)**2)
    np.fill_diagonal(w,0)
    den=np.sqrt(w.sum(1))
    x=np.linalg.eigh(w/np.outer(den,den))[1][:,-k:]
    x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    centers=[0]
    while len(centers)<k:
        d=cdist(x,x[centers]).min(1)
        d[centers]=-1
        centers.append(int(d.argmax()))
    means=x[centers]
    labels=None
    for _ in range(50):
        curr=cdist(x,means).argmin(1)
        if np.array_equal(curr,labels):
            break
        labels=curr
        means=np.array([x[labels==j].mean(0) for j in np.unique(labels)])
    return labels


def expand(cost,links,labels):
    # Binary min-cut per alpha. Double the Potts energy to keep capacities integral.
    n,k=cost.shape
    left,right=np.where(np.triu(links,1))
    def energy(a):
        return cost[np.arange(n),a].sum()+10*np.sum(a[left]!=a[right])
    for _ in range(10):
        old=energy(labels)
        for alpha in range(k):
            mat=np.zeros((n+2,n+2))
            keep=2*cost[np.arange(n),labels]
            move=2*cost[:,alpha]
            for u,v in zip(left,right):
                a=10*int(labels[u]!=labels[v])
                b=10*int(labels[u]!=alpha)
                h=10*int(labels[v]!=alpha)
                mat[u,v]=mat[v,u]=b+h-a
                move[u]+=h-b-a
                move[v]+=b-h-a
            mat[n,:n]=np.maximum(0,move-keep)
            mat[:n,n+1]=np.maximum(0,keep-move)
            cap=csr_matrix(np.rint(10000*mat).astype(np.int32))
            residual=cap-maximum_flow(cap,n,n+1).flow
            reachable=np.zeros(n+2,bool)
            reachable[n]=True
            while True:
                after=reachable|np.any(residual.toarray()[reachable]>0,axis=0)
                if np.array_equal(after,reachable):
                    break
                reachable=after
            trial=np.where(reachable[:n],labels,alpha)
            if energy(trial)<energy(labels)-1e-9:
                labels=trial
        if energy(labels)>=old-1e-9:
            break
    return np.unique(labels,return_inverse=True)[1].reshape(-1)


def phase(gram,edges):
    # Paid spectrum Gram matrix. Approximate the endmember mixture with
    # up to three extreme paid profiles per region and convex reconstruction.
    n=len(gram)
    labels=spectral(gram)
    require(len(np.unique(labels))==5,'spectral support')
    for step in range(4):
        centers=[]
        residual=[]
        for label in np.unique(labels):
            part=np.flatnonzero(labels==label)
            mean=gram[:,part].mean(1)
            centers.append(1-mean/np.sqrt(mean[part].mean()))
            if step:
                chosen=[part[mean[part].argmin()]]
                while len(chosen)<min(3,len(part)):
                    worst=np.max(gram[np.ix_(part,chosen)],axis=1)
                    worst[np.isin(part,chosen)]=np.inf
                    chosen.append(part[worst.argmin()])
                # Euclidean projection onto each possible active face.
                best=np.full(n,np.inf)
                for mask in range(1,2**len(chosen)):
                    ix=[p for j,p in enumerate(chosen) if mask&(1<<j)]
                    h=gram[np.ix_(ix,ix)]
                    b=gram[:,ix]
                    mat=np.ones((len(ix)+1,len(ix)+1))
                    mat[:-1,:-1]=h
                    mat[-1,-1]=0
                    weights=(np.c_[b,np.ones(n)]@np.linalg.pinv(mat))[:,:-1]
                    err=1+((weights@h-2*b)*weights).sum(1)
                    best=np.minimum(best,np.where(weights.min(1)>=-1e-7,err,np.inf))
                residual.append(np.maximum(0,best))
        cost=np.array(centers).T
        if step:
            err=np.array(residual).T
            cost=.75*cost+.25*err/np.maximum(err.sum(1,keepdims=True),1e-12)
        updated=expand(100*cost,edges,labels)
        if step and np.array_equal(labels,updated):
            break
        labels=updated
    return labels


def mapping(adj,laplace,anchors,signals):
    measured=np.array(anchors)
    rest=np.setdiff1d(np.arange(len(adj)),measured)
    y=phase(signals@signals.T,adj[np.ix_(measured,measured)])
    green=np.linalg.inv(laplace[np.ix_(rest,rest)])
    probs=green@adj[np.ix_(rest,measured)]@np.eye(y.max()+1)[y]
    require(np.allclose(probs.sum(1),1)and np.min(probs)>-1e-7,'harmonic')
    lab=np.zeros(len(adj),int)
    lab[measured]=y
    lab[rest]=probs.argmax(1)
    _,regions=connected_components(csr_matrix(adj*(lab[:,None]==lab)),directed=False)
    return regions,rest,green,probs


def risk_query(free,rest,green,probs):
    # Expected risk after clamping a queried node, integrated over its labels.
    take=np.searchsorted(rest,free)
    influence=green[:,take]/green.diagonal()[take]
    off=np.zeros_like(influence)
    for pc in probs.T:
        off=np.maximum(off,pc[:,None]-influence*pc[take])
    expected=np.zeros(len(free))
    for pc in probs.T:
        on=pc[:,None]+influence*(1-pc[take])
        expected+=(1-np.maximum(on,off)).sum(0)*pc[take]
    return int(free[expected.argmin()]) if np.isfinite(expected).all() else None


def fmi(x,y):
    def pairs(labels):
        bins=np.unique(labels,return_counts=True)[1].astype(float)
        return (bins@(bins-1))/2
    common=pairs(x*(len(x)+1)+y)
    scale=math.sqrt(pairs(x)*pairs(y))
    return float(common/scale)if scale else 0.


def predict(distance,obs,candidates,values):
    # Profile out the constant trend and optimize length, signal and noise.
    avg=values.mean()
    sd=values.std()
    if len(obs)==1 or sd<1e-12:
        return np.full(len(candidates),avg),np.full(len(candidates),max(abs(avg)/math.sqrt(2),1e-5))
    z=(values-avg)/sd
    within=distance[np.ix_(obs,obs)]**2
    initial=max(1e-4,np.sqrt(np.median(within[within>0])))
    def solve(theta,query=False):
        ell,amp,noise=np.exp(theta)
        k=amp**2*np.exp(-.5*within/ell**2)+np.eye(len(obs))*(noise**2+1e-9)
        inv=np.linalg.inv(k)
        const=inv.sum(0)@z/inv.sum()
        weight=inv@(z-const)
        if not query:
            return .5*(np.linalg.slogdet(k)[1]+(z-const)@weight)
        cross=amp**2*np.exp(-.5*(distance[np.ix_(candidates,obs)]/ell)**2)
        variance=amp**2+noise**2-((cross@inv)*cross).sum(1)
        return avg+sd*(const+cross@weight),sd*np.sqrt(np.maximum(variance,0))
    result=minimize(solve,np.log([initial,1,.1]),method='L-BFGS-B',
                    bounds=[(-7,2),(-5,3),(-7,2)],options={'maxiter':35})
    return solve(result.x,True)


def optimize(dist,regions,paid,step):
    ranked=[]
    for label in np.unique(regions):
        ids=np.flatnonzero(regions==label)
        obs=[i for i in ids if i in paid and math.isfinite(paid[i])]
        free=np.array([i for i in ids if i not in paid],int)
        if not len(free) or not obs:
            continue
        try:
            mu,sigma=predict(dist,obs,ids,np.array([paid[i]for i in obs]))
        except (np.linalg.LinAlgError,ValueError,FloatingPointError):
            continue
        if not (np.isfinite(mu).all() and np.isfinite(sigma).all()):
            continue
        ranked.append((float(mu.max()),ids,free,mu,sigma))
    if not ranked:
        return None
    _,ids,free,mu,sigma=max(ranked,key=lambda q:q[0])
    block=dist[np.ix_(ids,ids)]
    radius2=(block**2).mean(1)-(block**2).mean()/2
    edge=ids[radius2>=.49*radius2.max()]
    depth=dist[np.ix_(free,edge)].min(1)+.1
    beta=2*math.log(len(dist)*step**2*math.pi**2/.6)
    loc=np.searchsorted(ids,free)
    score=mu[loc]+math.sqrt(beta)*sigma[loc]-10*depth
    require(np.isfinite(score).all(),'UCB')
    return int(free[score.argmax()])


def run(data,dist,adj,slot,variant):
    bill=CompositionAccount()
    _,components=connected_components(csr_matrix(adj),directed=False)
    usable=[]
    paid={}
    visible=[]
    spectra=[]
    maps=[]
    gp_turn=1
    committed=False
    events=[]
    starters=np.random.Generator(np.random.PCG64(51000+slot)).choice(len(adj),8,replace=False)
    laplace=np.diag(adj.sum(1))-adj
    fallback=False
    for i in range(32):
        stability=None
        groups=None
        if i<8:
            site=int(starters[i])
            mode='start'
        else:
            if i==8:
                good=[q for q in paid.values() if math.isfinite(q)]
                center,spread=(min(good),max(good)-min(good)) if good and variant=='scaled' else (0.,1.)
                spread=spread or 1.
                fallback=len(set(good))<2
            site=None
            free=np.setdiff1d(np.arange(len(adj)),list(paid))
            unsupported=~np.isin(components,components[usable])
            mode='distance'
            labels=None
            if unsupported.any():
                subset=free[unsupported[free]]
                if len(subset):
                    free=subset
            elif len(usable)>=5:
                try:
                    labels,pool,green,p=mapping(adj,laplace,usable,np.array(spectra))
                except (np.linalg.LinAlgError,ValueError):
                    labels=None
                if labels is not None:
                    groups=int(labels.max()+1)
            maps.append(labels)
            if labels is not None and len(maps)>5 and maps[-5]is not None:
                stability=fmi(labels,maps[-5])
                if stability>=.8:
                    committed=True
            if committed:
                mode='distance'
                if labels is not None:
                    adjusted={t:(y-center)/spread for t,y in paid.items()}
                    try:
                        site=optimize(dist,labels,adjusted,gp_turn)
                    except (ValueError,np.linalg.LinAlgError,FloatingPointError):
                        site=None
                    if site is not None:
                        mode='GP'
                        gp_turn+=1
            elif labels is not None:
                if site is None:
                    mode='map'
                    site=risk_query(free,pool,green,p)
            if site is None:
                mode='distance'
                site=int(free[dist[np.ix_(free,list(paid))].min(1).argmax()])
        require(site not in paid and 0<=site<len(adj),'selection')
        bill.acquire(site,site)
        bill.characterize(site,site,('profile',))
        paid[site]=float(data['value'][site])
        release=[]
        if i==7 or i>7 and i%2==1:
            release=sorted(list(paid)[len(visible):])
            for t in release:
                profile=data['profile'][t].astype(float)
                profile-=profile.min()
                length=np.linalg.norm(profile)
                if math.isfinite(length) and length>0:
                    usable.append(t)
                    spectra.append(profile/length)
            visible.extend(release)
        events.append(dict(site=site,committed=committed,method=mode,fmi=stability,regions=groups,release_version=0 if i<8 else (i-6)//2,scale_fallback=fallback,
                           valid=math.isfinite(paid[site]),released=release,charged=bill.spent))
    require(bill.closed()and len(set(visible))==len(paid)==32,'price')
    return events
def main():
    lock=json.loads((ROOT/'lock.json').read_bytes())
    for name,h in lock['files'].items():
        require(sha(ROOT/name)==h,name)
    paths=[]
    for frame in lock['frames']:
        j=frame['index']
        with np.load(ROOT/frame['job_file'],allow_pickle=False)as archive:
            lib={k:archive[k]for k in archive.files}
        coords=lib['fractions']
        require(np.isfinite(coords).all()and np.allclose(coords.sum(1),1),'known sites')
        dist=cdist(coords,coords)/math.sqrt(2)
        adj=graph(dist)
        for start in range(1,21):
            slot=10000+100*j+start
            for arm in ('scaled',):
                history=run(lib,dist,adj,slot,arm)
                paths.append(dict(library=frame['key'],slot=slot,start=start,arm=arm,history=history))
        print('finished',j,len(paths),flush=True)
    require(sum(len(q['history'])for q in paths)==lock['attempts']==1280,'attempts')
    (ROOT/'paths.json').write_text(json.dumps(paths,allow_nan=False))
    (ROOT/'status.json').write_text(json.dumps(dict(lock=sha(ROOT/'lock.json'),actions=1280,
        paths=sha(ROOT/'paths.json'),numpy=np.__version__,scipy=scipy.__version__)))


if __name__=='__main__':
    main()
