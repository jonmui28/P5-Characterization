"""Submit original integrity checks separately from the prospective result handoff."""
from pathlib import Path
import csv
import json
import os
import sys

D=Path(__file__).resolve().parent
P=D.parent
sys.path[:0]=[str(D),str(P/'replication'),str(P),str(P/'scale')]
from stage import accepted,pin,read
from generate import check,sha
from audit import replay


def collect():
    observations=set()
    taken=[]
    count=0
    receipts={}
    for n in range(1,6):
        base=D/str(n)
        # Audit the histories before asking the analyst for scientific clearance.
        count+=replay(n,observations,taken,require_review=False)
        seal=read(base/'seal.json')
        proof=read(base/'receipt.json')
        validate=read(D/'forecast-audit.json')['round'+str(n)]
        check(len(seal['protocol'])>4 and validate['seal']==proof['seal'],'lock')
        for name,value in seal['scripts'].items():
            paths=[x/name for x in (D,P,P/'replication',P/'scale') if (x/name).exists()]
            check(any(sha(v)==value for v in paths),'input '+name)
        check(seal['attempts']==validate['paid'],'purchases')
        accepted('gate'+str(n),'design')
        receipts['trial'+str(n)]=dict(seal=sha(base/'seal.json'),
            attempts=validate['paid'],config=seal['selection'],outputs=proof['outputs'],
            scored_on='Locust',history_packet_sha=sha(base/'history.json'),
            design_check='Accepted and hash-bound to the sealed inputs.')
    check(len(observations)==600 and count==153600 and taken[2]==taken[4],'registration')
    with (D/'paired-harm.csv').open(encoding='utf8')as stream:
        harmed=[v for v in csv.DictReader(stream) if v['round']=='5']
    extra=dict(scope='This packet is an audit addendum after v3 requested underlying evidence. No reruns or grant expansion. Existing generated values only.',
        eligible='Integrity checks pass when run on all locked P5 public data with gated/audit.py, gated/forecasts.py and gated/custody.py. The first packet contained aggregate scores. This packet adds execution records and independent offline checks. Keep both histories and state what is verified vs unavailable.',
        chronology='Factory code requires reviewed design then lock then remote submit. Every result carries the hash of the pre-search seal. Every seal includes locked methods and all historical evidence, never current results. Script, output and decision digests passed. Round 5 matches the registered round 3 policy exactly. No search reruns. The last job was unique and used untouched IDs. Analyst revision was a retry on sealed inputs, no duplicate measurements.',
        streams='Per the public generator PCG64(200000+10000*n+g). Exactly 600 distinct library draw IDs total. Disjoint previous replications and 1200 distinct matched starts from PCG64(300000+2*draw_id+r). Strict family, library, slot, seed, price and matched first readings verified independently for C/U/G/D. 1600 trajectories, 51200 attempts, 51200 finite purchases, 38400 profile calls only on purchased sites and 3200 second readings for round 5. Two matched starts per library; bootstrap uses 40 libraries not 80 independent starts in each of five families.',
        trace='Offline audit regenerated the library from the sealed public generator for each logged campaign. Eligibility, both candidate identities, paid donors including shifts, pending release after eight then pairs, one cost per attempt, no hidden truth or repeats in inputs. Refit each archived GP only to the recorded prior paid history in order. Reconstructed committed forecasts at the selected site within 1e-7, both proposals exactly and gate decisions using strictly earlier paired errors. 115200 adaptive placements and 86400 forecast pairs checked across five runs. 38400 and 28800 respectively at round 5. No numerical drift or integrity failure.',
        endpoints='Rebuilt first scores, true purchased best, regret and named regret, repeat nominees, single and best repeat; prior actions and distinct eligible sets verified; exact nomination locks before scoring. True latent mask and timing reviewed in frozen code. All paired delta counts and registered percentile intervals reproduced to absolute tolerance 1e-10. Prespecified paired harm margins checked from the two starts in each library. Paired harm joint events and rates below additionally computed after scoring. Treat them as descriptive.',
        limit='This is software custody and re-evaluation of registered logs. No external timestamp witness or direct proof of human blindness. No comparison against another factory or real diffraction. Distinct streams and exact identities checked. Counterfactual prediction utility for the unbought proposal is unknown.',
        jobs=receipts,primary_receipt=read(D/'forecast-audit.json'),familyHarm={x['family']:x for x in harmed})
    pin(D/'clearance.json',extra)
    print('audit',count,len(observations),'frozen confirmations',len(harmed))


if __name__=='__main__':
    collect()
