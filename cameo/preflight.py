"""Independent custody, public-only alignment and acquisition path preflight."""
from stage import *
import sys
import ast
import platform

sys.path.insert(0,str(P/'scale'))
import worker as w


def preflight():
    action,table=validate()
    raw=(D/'worker.py').read_text()
    ast.parse(raw)
    assert raw.index('bill.acquire(site,site)')<raw.index("data['value'][site]")
    assert raw.count("data['profile']")==1 and 'for t in release:'in raw
    assert 'i-7' in raw and 'len(maps)>5' in raw and 'maps[-5]' in raw
    roster={}
    for frame in meta['frames']:
        path=P/'.local'/'measured'/frame['job_file']
        with np.load(path,allow_pickle=False)as data:
            index=frame['index']
            slots=[]
            x=data['fractions']
            distance=w.cdist(x,x)/w.math.sqrt(2)
            graph=w.graph(distance)
            n,group=w.connected_components(w.csr_matrix(graph),directed=False)
            for r in range(1,21):
                slot=10000+100*index+r
                base=action[slot,'C'][:8]
                profiles=data['profile'][base]
                assert np.isfinite(profiles).all()and (np.ptp(profiles,axis=1)>0).all()
                assert len(set(base))==8 and len(x)-len(base)>=24
                free=np.setdiff1d(np.arange(len(x)),base)
                assert np.isfinite(distance[np.ix_(free,base)]).all()
                releases=[8+2*(t//2) for t in range(24)]
                assert releases==[len(base)+2*(t//2)for t in range(24)]
                assert all(len(x)-t-8>0 for t in range(24))
                good=data['value'][base]
                good=good[np.isfinite(good)]
                slots.append(dict(slot=slot,ordered_ids=data['ids'][base].tolist(),
                          range_fallback=len(set(good))<2,visible_components=len(set(group[base])),
                          signatures={a:hashlib.sha256(np.array(action[slot,a],'<i8').tobytes()).hexdigest()
                                      for a in ('C','B','J')}))
            roster[frame['key']]=dict(starts=slots,n=len(x),components=n,
                missing=frame['unusable_charged'],hash=sha(path),arrays=frame['array_sha256'])
    checks=dict(source_seals='Original public loader, rebuild manifest, ordered rosters, joins, endpoint direction, channel conditions and data hashes checked against frozen receipts; neither roster modified.',
        verification='All 120 C/B/J historical scores recomputed on their 32 distinct paid visits, matching charges, ordered PCG64 starts and trajectories. All 40 eight-site starts have paid XRD. No candidate checks by policies. Excluded frames retain holds.',
        tests='Prepurchase access/clock checked statically. Masked registered starts inspected by independent operator. No test queries. At every adaptive step at least 300 distinct candidates initially or at least 300 prior to last choice for oxide, with finite composition distances. If unsupported take farthest free within unrepresented component. With fewer than five usable profiles or failed five-way seed, use global farthest. Constant/single score scale 1, no paid score defaults 0/1; no fit falls back to risk then distance. A repeated map can only enable GP after five adaptive choices. Every selection checked distinct and charged, including missing endpoints. No fictitious data.',
        implementation=(D/'transfer.md').read_text(),roster=roster,
        hashes={p.relative_to(P).as_posix():sha(p)for p in [D/'worker.py',D/'transfer.md',D/'stage.py',D/'preflight.py',L/'receipt.json',L/'trajectories.csv',L/'purchases.json.gz',L/'lock.json',P/'roles.lock.json']},
        execution='Registered v3 Locust custodian. Upon clearance only, freeze separate protocol and job lock and run the approved exact two arms under single thread Python with SciPy and NumPy. No previously held chemistry. No reopening of control budgets. No new labs.')
    pin(D/'checks.json',checks)
    print(w.scipy.__version__,[(k,len(x['starts']),x['components'])for k,x in roster.items()])


if __name__=='__main__':
    preflight()
