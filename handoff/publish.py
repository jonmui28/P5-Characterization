"""Log public start-aggregated CAMEO replay results to the configured P5 service."""
from stage import P,D,read,pin,sha


def metrics(r):
    item=dict(attempts=640,comparisons=20,budget=32,adaptive=24,seeds=8)
    for name in ('ceiling','ties','records','available'):
        item[name]=r[name]
    for arm,summary in r['arms'].items():
        for key,v in summary.items():
            item[arm+'.'+key]=float(v)
    for label,results in r['pairs'].items():
        def register(prefix,info):
            for key,v in info.items():
                if key=='bounds':
                    item[prefix+'.p025'],item[prefix+'.p975']=v
                elif type(v)in (float,int):
                    item[prefix+'.'+key]=float(v)
        prefix=label.replace('-','_vs_')
        register(prefix,results)
        if 'median' in results:
            register(prefix+'.sensitivity',results['median'])
    return item


def publish():
    from research_factory.study_tracking import publish_study
    assert all(sha(D/q)==v for q,v in read(D/'receipt.json')['outputs'].items())
    receipts=[]
    for frame in read(D/'lock.json')['frames']:
        lib=frame['key']
        values=metrics(read(D/'report.json')['measured'][lib])
        r=publish_study(P/'.local'/'tracking','P5-Characterization','p5-fixed-switch-'+lib+'-v1',values)
        assert r['verified']and r['metrics']==len(values)
        receipts.append({k:r[k] for k in ('experiment','series','run','metrics','sha256','verified')})
        print(lib,r['experiment'],r['metrics'],r['verified'],flush=True)
    pin(D/'tracking.json',receipts)


if __name__=='__main__':
    publish()
