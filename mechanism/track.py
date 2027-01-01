"""Publish aggregate simulation metrics via the factory and verify readback."""
from pathlib import Path
import csv
import json
from research_factory.study_tracking import publish_study

M=Path(__file__).resolve().parent
P=M.parent
audit=json.loads((M/'audit.json').read_bytes())
assert audit['kind']=='synthetic' and audit['campaigns']==700 and audit['purchases']==22400
series={}
for name in ('policies','pairs'):
    with (M/(name+'.csv')).open(encoding='utf8')as f:
        for row in csv.DictReader(f):
            log=series.setdefault(row['library'],dict(synthetic=1,sites=231,slots=20,credits=32))
            if name=='policies':
                fields=['first','second','gain','changed','covariance','boundary','rescale']
                prefix=row['arm']
            else:
                fields=['mean','low','high','wins','ties','losses']
                prefix=row['endpoint']+'.'+row['contrast'].replace('-','_minus_')
            for k in fields:
                log[prefix+'.'+k]=float(row[k])
assert len(series)==5
verified=[]
for name,stats in series.items():
    try:
        receipt=publish_study(P/'.local'/'tracking','P5-Characterization','synthetic-'+name+'-v1',stats)
        assert receipt['verified'] and receipt['metrics']==len(stats)
        verified.append({k:receipt[k]for k in ('experiment','series','run','metrics','sha256','verified')})
        print(name,'verified')
    except Exception as exc:
        status=getattr(exc,'code',None) or getattr(getattr(exc,'response',None),'status_code',None)
        if status is None:
            import re
            code=re.search(r'\b(401|403|500|502|503|504)\b',str(exc))
            status=int(code[1]) if code else type(exc).__name__
        print('MLflow error',status)
        break
state=dict(verified=verified,pending=list(series)[len(verified):])
(M/'tracking.json').write_bytes((json.dumps(state,indent=2)+'\n').encode())
if state['pending']:
    raise SystemExit(1)
