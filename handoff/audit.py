"""Offline integrity checks for the reported comparison. No policy calls."""
import csv
from stage import *


def audit():
    assert __debug__
    summary=read(D/'report.json')['measured']
    receipt=read(D/'receipt.json')
    lock=read(D/'lock.json')
    for name,digest in lock['protocol'].items():
        assert sha(P/name)==digest,name
    for name,h in receipt['outputs'].items():
        assert sha(D/name)==h,name
    assert sha(D/'lock.json')==receipt['lock']
    assert len(read(D/'paths.json'))==40
    logs=list(csv.DictReader((D/'comparison.csv').open()))
    assert len(logs)==len({(t['arm'],t['slot'])for t in logs})==200
    total=0
    for key,q in summary.items():
        sample=np.random.Generator(np.random.PCG64(830000+q['index'])).integers(0,20,size=(10000,20))
        def values(arm,s):
            group=sorted((r for r in logs if r['library']==key and r['arm']==arm),key=lambda r:int(r['start']))
            assert [int(r['start'])for r in group]==list(range(1,21))
            return np.array([float(v[s])for v in group])
        for label,z in q['pairs'].items():
            l,r=label.split('-')
            assert np.array_equal(values(l,'initial'),values(r,'initial'))
            for field,stats in [('score',z)]+([('median_score',z['median'])]if 'median' in z else []):
                delta=values(l,field)-values(r,field)
                assert np.isclose(delta.mean(),stats['mean'],atol=1e-13,rtol=0)
                assert np.allclose(np.percentile(delta[sample].mean(1),[2.5,97.5]),stats['bounds'],atol=1e-13,rtol=0)
                assert [np.sum(delta>0),np.sum(delta==0),np.sum(delta<0)]==[stats['wins'],stats['ties'],stats['losses']]
                total+=1
        for arm in ('latched','scaled'):
            assert np.all(values(arm,'gp')+values(arm,'map_steps')+values(arm,'distance_steps')==24)
        for arm in q['arms']:
            assert sum(values(arm,'hit'))==q['arms'][arm]['hits']
    assert len({entry['run']for entry in read(D/'tracking.json')if entry['verified']})==2
    print(total,'paired intervals recomputed from 200 terminal records. Release and implementation hashes match.')


if __name__=='__main__':
    audit()
