"""Generate fixed, paired P5 simulated spectra and material properties. No laboratory data."""
from pathlib import Path
import hashlib
import json
import numpy as np

MAPS=('edge_link','edge_break','inside_link','inside_break','null')
KIND='synthetic'


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def make():
    integers=np.array([(i,j,20-i-j)for i in range(21)for j in range(21-i)],dtype=int)
    x=integers/20.
    a,b,c=x.T
    q=np.linspace(0.,1.,256)
    d=a-.5-.12*np.sin(2*np.pi*b)
    h=np.sin(4*np.pi*b)
    s=1/(1+np.exp(-d/.035))
    rng=np.random.Generator(np.random.PCG64(52001))
    e=rng.normal(0,.02,(len(x),len(q)))
    first=rng.normal(0,.2,len(x))
    repeat=rng.normal(0,.2,len(x))
    order=rng.permutation(len(x))
    v=h[order]
    left=np.exp(-.5*((q[None,:]-(.25+.03*h[:,None]))/.025)**2)
    right=np.exp(-.5*((q[None,:]-(.70-.03*h[:,None]))/.025)**2)
    profiles=(1-s[:,None])*left+s[:,None]*right+e
    linked,broken={},{}
    peak=lambda m:5*np.exp(-((d-m)/.08)**2)
    for loc,m in [('edge',0.),('inside',.25)]:
        linked[loc]=10+peak(m)+2*h
        broken[loc]=10+peak(m)+2*v
    key=[linked['edge'],broken['edge'],linked['inside'],broken['inside'],10+2*v]
    latent=np.asarray(key)
    assert x.shape==(231,3)and np.array_equal(integers.sum(1),np.full(231,20))
    assert len(set(map(tuple,integers)))==231 and list(map(tuple,x))==sorted(map(tuple,x))
    assert np.array_equal(np.sort(h),np.sort(v))and not np.array_equal(h,v)
    assert np.allclose(latent[0]-latent[1],latent[2]-latent[3])
    assert np.allclose(latent[1]-latent[4],peak(0))and np.allclose(latent[3]-latent[4],peak(.25))
    assert np.isclose(d[np.argmax(peak(0))],0) and np.isclose(d[np.argmax(peak(.25))],.25)
    assert np.all(np.isfinite(profiles))and all(np.ptp(profiles,axis=1)>0)
    return dict(composition=x,grid=q,profiles=profiles,initial=latent+first,repeat=latent+repeat,
                expectation=latent,offset=d,linked=h,permutation=order,
                phase=(d>=0).astype('int8'),map_ids=np.array(MAPS),kind=np.array(KIND))


def serialize(data,path):
    np.savez_compressed(path,**data)
    return {k:dict(shape=list(a.shape),dtype=str(a.dtype),sha256=hashlib.sha256(a.tobytes()).hexdigest())
            for k,a in data.items()}


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    fixtures=make()
    out=root/'synthetic.npz'
    receipt=dict(kind=KIND,seed=52001,site_count=len(fixtures['composition']),
        generator_sha256=sha(Path(__file__)),arrays=serialize(fixtures,out),
        maps=list(MAPS),permutation_fixed_points=int(sum(fixtures['permutation']==np.arange(231))),
        role='Synthetic benchmark only. The policy gets composition and its own purchased channels.')
    (root/'fixture.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
