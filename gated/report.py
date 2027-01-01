"""Render every registered family, including the control and all unsuccessful trials."""
from pathlib import Path
import json
import csv
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]/'replication'))
from stage import accepted,decode,read
from generate import MAPS,check

D=Path(__file__).resolve().parent
P=D.parent
names=['Boundary, linked','Boundary, reassigned','Interior, linked','Interior, reassigned','No ridge']


def make():
    rows=[]
    tests=[]
    for n in range(1,6):
        h=D/str(n)
        evidence=read(h/'summary.json')
        with (h/'decisions.csv').open(encoding='utf8')as stream:
            decisions=list(csv.DictReader(stream))
        limits=evidence['custody']
        final=accepted('learn'+str(n),'analysis')
        review=sorted((P/'records').glob(f'learn{n}-review-*.json'))[-1]
        plan=sorted((P/'records').glob(f'gate{n}-design-*.json'))[-1]
        choice=decode(n)
        label='{model}, {loss}, {warm} minimum, {margin:.0%} margin, window {window}'.format(**choice)
        tests.append(dict(id=n,label=label,job=read(h/'receipt.json')['slurm_job_id'],started=limits['campaigns'],
                          conclusion=final['scientific_conclusion']['claim'],plan=plan.name,review=review.name))
        for name,display in zip(MAPS,names,strict=True):
            unit=evidence[name]
            arm=unit['arms']['G']
            s=unit['pairs']['G-C']
            available=[r for r in decisions if r['family']==name and r['arm']=='G']
            left,right=s['bounds'][1:3]
            fields=dict(trial=n,kind='confirmation' if n==5 else 'exploratory',family=name,label=display,
                libraries=len(available)//2,starts=len(available),model=choice['model'],loss=choice['loss'],warm=choice['warm'],
                margin=choice['margin'],window=choice['window'],mean=s['mean'],low=left,high=right,low99=s['bounds'][0],high99=s['bounds'][3],
                win=s['wins'],tie=s['ties'],loss_count=s['losses'],large_loss=s['loss_ge1'],large_gain=s['gain_ge1'],
                both_optimal=s['both_optimal'],both_miss=s['both_miss'],tied_gap_gt1=s['tied_gap_gt1'],
                worst_loss=s['worst_loss'],aligned_minus_shift=unit['pairs']['G-D']['mean'],
                gated_minus_always=unit['pairs']['G-U']['mean'],always_minus_composition=unit['pairs']['U-C']['mean'],
                true_best=arm['best'],recommendation_regret=arm['named_regret'],top_repeat_diff=s['nominee_repeat'],
                best_repeat_diff=s['best_repeat'],purchased_optimal_rate=arm['hit'],named_optimal_rate=arm['named'])
            for col in ('gate_open','direct_changes','different_path','different_set','any_lower_loss'):
                fields[col]=sum(int(a[col]) for a in available)
            check(fields['win']+fields['tie']+fields['loss_count']==len(available),'pairs')
            check(fields['both_optimal']+fields['both_miss']==fields['tie'],'ties')
            rows.append(fields)
    with (D/'by-family.csv').open('w',encoding='utf8',newline='')as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    chunks=[]
    for t in tests:
        i=t['id']
        body=[f"## Round {i} · {t['label']}",'',
            f"[Proposed method](../records/{t['plan']}) · [Plan lock]({i}/seal.json) · [Locust job {t['job']}]({i}/receipt.json) · [V3 assessment review](../records/{t['review']}) · [MLflow readback]({i}/tracking.json)",'',
            t['conclusion'],'',
            '| Setting | G−C [95%] | Better / tie / worse | Loss ≥1 | G−U | G−D | Gate open / changed | Distinct paid sets |',
            '|---|---:|---:|---:|---:|---:|---:|---:|']
        for r in rows:
            if r['trial']!=i:
                continue
            line='| {label} | {mean:+.4f} [{low:+.4f}, {high:+.4f}] | {win} / {tie} / {loss_count} | {large_loss} | {gated_minus_always:+.4f} | {aligned_minus_shift:+.4f} | {gate_open} / {direct_changes} | {different_set} / {starts} |'
            body.append(line.format(**r))
        body+=['',f"[V3 handoff]({i}/history.json) · [All trajectory scores]({i}/runs.csv) · [All purchase histories]({i}/purchases.json.gz) · [Decision diagnostics]({i}/decisions.csv) · [All paired comparisons]({i}/summary.json)",'']
        chunks+='\n'.join(body)+'\n',
    (D/'rounds.md').write_bytes(('# Five searches designed by v3\n\nAll outputs are synthetic. The units are simulated S/cm. Gate and change counts refer to adaptive decisions. A change uses a different site than composition would select from the gated history. Each matched start contributes one paired endpoint. Intervals resample whole libraries. The profiles in D were reassigned only among purchased sites in the same release. [Protocol and interpretation](README.md).\n\n'+'\n'.join(chunks).rstrip()+'\n').encode())


if __name__=='__main__':
    make()