"""Publish numeric summaries of the five independent library families."""
from pathlib import Path
import csv
import json
from hashlib import sha256
from research_factory.study_tracking import publish_study

F=Path(__file__).resolve().parent
P=F.parent
custody=json.loads((F/'custody.json').read_bytes())
for file,expected in custody['returned'].items():
    if sha256((F/file).read_bytes()).hexdigest()!=expected:
        raise ValueError('score drift '+file)
with (F/'paired.csv').open(encoding='utf8')as stream:
    comparisons=list(csv.DictReader(stream))
with (F/'arms.csv').open(encoding='utf8')as stream:
    policies=list(csv.DictReader(stream))
results=[]
for stratum in json.loads((F/'evidence.json').read_bytes())['custody']['strata']:
    stats=dict(synthetic=1,sites=231,libraries=40,matched_starts=80,budget=32,campaigns=720,
               secondary_readings=1440,starting_compositions=8)
    for row in policies:
        if row['stratum']==stratum:
            for field in ('best','regret','found','identified','named','first','repeat1','second'):
                stats[row['arm']+'.'+field]=float(row[field])
    for row in comparisons:
        if row['stratum']==stratum:
            key=row['contrast'].replace('-','_minus_')
            for field in ('best','best_low','best_high','wins','ties','losses','both_hit','both_miss','tie_room','harm','gain','worst_loss'):
                stats[key+'.'+field]=float(row[field])
            if row['contrast']=='J-C':
                for field in ('lower99','upper99','identified','second','repeat1'):
                    stats[key+'.'+field]=float(row[field])
    receipt=publish_study(P/'.local'/'tracking','P5-Characterization','independent-'+stratum+'-v1',stats)
    if not (receipt['verified'] and receipt['metrics']==len(stats)):
        raise ValueError('Readback failed '+stratum)
    results.append({k:receipt[k]for k in ('experiment','series','run','metrics','sha256','verified')})
    print(stratum,len(stats),receipt['verified'],flush=True)
(F/'tracking.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
