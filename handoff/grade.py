"""Custodian-only record audit, historical replay and matched estimation."""
from stage import *
import math
import io
import itertools
from statistics import mean


def compute():
    assert __debug__
    tickets,table=validate()
    plan=read(D/'registration.json')
    lock=read(D/'lock.json')
    out,=EXEC.glob('locust-*')
    receipt=read(out/'_receipt.json')
    paths=read(out/'paths.json')
    status=read(out/'status.json')
    outputs={n:sha(out/n)for n in plan['job']['outputs']}
    assert receipt['outputs']==outputs and status['actions']==1280
    assert status['lock']==sha(D/'lock.json') and status['paths']==outputs['paths.json']
    assert len(paths)==40
    for n in outputs:
        if not (D/n).exists():
            shutil.copyfile(out/n,D/n)
        assert sha(D/n)==outputs[n]
    pin(D/'receipt.json',dict(backend='Locust',slurm_job_id=receipt['slurm_job_id'],python=receipt['python'],outputs=outputs,**status))
    methods=['latched','scaled','C','B','J']
    previous={p['slot']:p['history']for p in read(P/'cameo/paths.json')if p['arm']=='scaled'}
    assert len(previous)==40
    rows=[]
    report={}
    for frame in lock['frames']:
        j=frame['index']
        key=frame['key']
        with np.load(P/'.local'/'measured'/frame['job_file'],allow_pickle=False)as data:
            target=data['value']
            original=data['record']
            site=data['ids']
            secondary=data['secondary']
        opt=np.nanmax(target)
        allsites=np.flatnonzero(target==opt)
        trials={}
        for path in paths:
            if path['library']!=key:
                continue
            assert path['arm']=='scaled'
            slot,arm=path['slot'],'latched'
            prior=previous[slot]
            committed=False
            tickets[slot,'scaled']=[e['site']for e in prior]
            trials[slot,'scaled']=prior
            log=path['history']
            assert arm=='latched' and len(log)==32
            chosen=[t['site']for t in log]
            assert len(set(chosen))==32 and chosen[:8]==tickets[slot,'C'][:8]
            for b,u in enumerate(log,1):
                assert b==u['charged'] and np.isfinite(target[u['site']])==u['valid']
                released=sorted(chosen[:8]if b==8 else chosen[b-2:b])if b>=8 and b%2==0 else []
                assert u['released']==released
                assert (u['method']=='start')==(b<=8)
                if not committed and b>=14 and u['fmi']is not None and u['fmi']>=.8:
                    committed=True
                assert u['committed']==committed
                if not committed:
                    assert chosen[b-1]==prior[b-1]['site']
                if u['method']=='GP':
                    assert committed
                if committed:
                    assert u['method']in ('GP','distance')
            trials[slot,arm]=log
            tickets[slot,arm]=chosen
        assert len(trials)==40 and {v for _,v in trials}=={'scaled','latched'}
        by={}
        for start in range(1,21):
            slot=10000+100*j+start
            for arm in methods:
                picked=tickets[slot,arm]
                y=target[picked]
                available=np.flatnonzero(np.isfinite(y))
                assert len(available)>0
                score=float(y[available].max())
                hit=np.flatnonzero(y==opt)
                position=int(np.flatnonzero(y==score)[0])
                nominee=picked[position]
                log=trials.get((slot,arm),[])[8:]
                gp=[i+9 for i,t in enumerate(log)if t['method']=='GP']
                row=dict(library=key,start=start,slot=slot,arm=arm,score=score,best_native=float(original[nominee]),
                    best_id=int(site[nominee]),initial=float(np.nanmax(y[:8])),hit=int(score==opt),
                    first_hit=int(hit[0]+1)if len(hit)else None,first_best=position+1,failed=32-len(available),
                    ties=int(sum(y==score)),gap=float(opt-score),gp=len(gp)if log else None,
                    map_steps=sum(t['method']=='map'for t in log)if log else None,
                    distance_steps=sum(t['method']=='distance' for t in log)if log else None,
                    switches=sum(q['method']!=t['method'] for q,t in zip(log,log[1:]))if log else None,
                    first_gp=gp[0]if gp else None,scale_fallback=int(log[0]['scale_fallback'])if log else None,
                    median_score=float(np.nanmax(secondary[picked]))if j==0 else None)
                for control in ('C','B','J'):
                    old=tickets[slot,control]
                    row['changed_vs_'+control]=sum(x!=y for x,y in zip(picked,old))
                    row['new_vs_'+control]=len(set(picked)-set(old))
                for t in (8,12,16,20,24,28,32):
                    row['best_'+str(t)]=float(np.nanmax(y[:t]))
                rows.append(row)
                by.setdefault(arm,[]).append(row)
        summary={}
        for arm,group in by.items():
            detail={}
            for k in group[0]:
                if k in ('library','start','slot','arm','best_id'):
                    continue
                vals=[q[k]for q in group if q[k]is not None]
                if vals:
                    detail[k]=float(mean(vals))
            detail['hits']=sum(q['hit']for q in group)
            detail['ever_GP']=sum(bool(q['gp'])for q in group)
            detail['fallback_scales']=sum(bool(q['scale_fallback'])for q in group)
            summary[arm]=detail
        draws=np.random.default_rng(830000+j).integers(0,20,size=(10000,20))
        pairs={}
        for left,right in itertools.combinations(methods,2):
            if left=='C':
                left,right=right,left
            if left=='B'and right=='J':
                left,right=right,left
            def matched(field):
                z=np.array([a[field]-b[field]for a,b in zip(by[left],by[right],strict=True)])
                assert np.isfinite(z).all()
                bounds=np.percentile(z[draws].mean(1),[2.5,97.5])
                return dict(mean=float(z.mean()),bounds=bounds.tolist(),starts=z.tolist(),
                    wins=int(sum(z>0)),ties=int(sum(z==0)),losses=int(sum(z<0)),
                    low_leave_one=float((z.sum()-z.max())/19),high_leave_one=float((z.sum()-z.min())/19))
            outcome=matched('score')
            if j==0:
                outcome['median']=matched('median_score')
            pairs[left+'-'+right]=outcome
        report[key]=dict(index=j,arms=summary,pairs=pairs,ceiling=float(opt),ties=len(allsites),
            records=len(target),available=int(np.isfinite(target).sum()),ceiling_id=site[allsites].tolist(),
            units=frame['units'],timeline={k:[q['gp']for q in by[k]]for k in methods[:2]})
    stream=io.StringIO()
    outcsv=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    outcsv.writeheader()
    outcsv.writerows(rows)
    dst=D/'comparison.csv'
    blob=stream.getvalue().encode()
    if not dst.exists():
        dst.write_bytes(blob)
    assert dst.read_bytes()==blob
    pin(D/'report.json',dict(controls='Persistent corrected switch versus previous scaled arm with recurrent map checking and all-decision exploration clock. Predecessor evaluated already. Existing C, B, J aligned on exact registered IDs and eight starts. Earlier results already known. Starts paired by same chemistry only. No Ag. Limited registration across copies and no intrinsic coating conclusions. Higher scores better. No native arm in this correction. Previously native used original numerical scale with -10 per edge distance, scaled normalizes on initial range only. Use only GP decision counts for new methods. Numbers of starts are not independent samples of materials.',
        delivery='Locust masked release and receipt verified. Terminal score at 32 choices including charged absent sensors. Fixed budget 1280.',
        measured=report))
    for k,v in report.items():
        print(k,[(a,q['hits'],round(q['score'],6),q.get('gp'))for a,q in v['arms'].items()])
        print([(a,round(q['mean'],6),np.round(q['bounds'],6).tolist(),q['wins'],q['ties'],q['losses'])for a,q in v['pairs'].items()if a.startswith('latched-')])


if __name__=='__main__':
    compute()
