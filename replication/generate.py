"""Paired finite-pool synthetic libraries. No measured materials data."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

MAPS=('edge_link', 'edge_break', 'inside_link', 'inside_break', 'null')
ARMS=('C','B','S','J','B_shift','S_shift','J_shift','R','RB')
LIBRARIES=40
STARTS=2
COUNT=LIBRARIES*len(MAPS)
BUDGET=32
TOTAL=COUNT*STARTS*len(ARMS)*BUDGET
ROOT=Path(__file__).resolve().parent


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def check(condition,message):
    if not condition:
        raise ValueError(message)


def random(seed):
    return np.random.Generator(np.random.PCG64(seed))


def starts(g,r):
    return random(300000+2*g+r).choice(231,8,replace=False).tolist()


def draw(g):
    """One draw per library, including the signal permutation in linked cases."""
    rng=random(200000+g)
    grid=np.array([(i,j,20-i-j) for i in range(21) for j in range(21-i)])/20.
    a,b,_=grid.T
    q=np.arange(256)/255
    u,w=rng.uniform(0,2*np.pi,2)
    center=rng.uniform(.43,.53)
    amplitude=rng.uniform(.08,.15)
    interior=rng.uniform(.19,.30)
    height=rng.uniform(4,6)
    width=rng.uniform(.06,.10)
    offset=a-center-amplitude*np.sin(2*np.pi*b+u)
    signal=np.sin(4*np.pi*b+w)
    mix=1/(1+np.exp(-offset/.035))
    left=np.exp(-.5*((q[None,:]-(.25+.03*signal[:,None]))/.025)**2)
    right=np.exp(-.5*((q[None,:]-(.70-.03*signal[:,None]))/.025)**2)
    spectra=(1-mix[:,None])*left+mix[:,None]*right+rng.normal(0,.02,(231,256))
    noise=rng.normal(0,.2,231)
    second=rng.normal(0,.2,231)
    permutation=rng.permutation(231)
    group=g//LIBRARIES
    effect=signal if group in (0,2) else signal[permutation]
    peak=0 if group==4 else height*np.exp(-((offset-(interior if group>=2 else 0))/width)**2)
    truth=10+peak+2*effect
    check(np.isfinite(spectra).all() and np.ptp(spectra,axis=1).min()>0,'invalid profile')
    check(np.isfinite(truth).all(),'invalid target')
    return dict(sites=grid,profiles=spectra,initial=truth+noise,repeat=truth+second,
                truth=truth,parameters=np.array([u,w,center,amplitude,interior,height,width]),
                permutation=permutation)



def fingerprint(data):
    """Identify this exact realization on the execution host."""
    return {name:sha256(value.tobytes()).hexdigest() for name,value in data.items()}
