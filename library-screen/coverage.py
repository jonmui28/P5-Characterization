"""A measurement-coverage screen only. No optimal site, GP, BO or acquisition experiments.

Python 3.11+, pandas, numpy. Default cache is ignored by the P5 repository. The first
call validates the public extracts, writes a manifest, and never exports response values.
"""
import json,hashlib,re,io,struct,sys,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
proj=HERE.parent
read=lambda p:json.loads(p.read_bytes())
import urllib.request as request
def geturl(url):
 req=request.Request(url,headers={'User-Agent':'P5-Public-Library-Audit/1.0'})
 return request.urlopen(req,timeout=21)
import zipfile,numpy as np,pandas as pd,urllib.parse as urlp
vault=proj/'.local'/'library-screen'
vault.mkdir(exist_ok=True,parents=True)
if not __debug__:
 raise RuntimeError('Run without -O to keep all custody checks active')
def manifest(id):
 p=vault/(str(id)+'.json')
 if not p.exists():
    info=json.load(geturl('https://zenodo.org/api/records/'+str(id)))
    p.write_bytes(json.dumps(info,indent=2).encode())
 return read(p)
def artifact(id,name,limit=90000000):
 file=vault/(str(id)+'_'+name.replace('/','_'))
 r=next(k for k in manifest(id)['files']if k['key']==name)
 assert r['size']<limit
 if not file.exists():
    uri='https://zenodo.org/records/'+str(id)+'/files/'+urlp.quote(name)+'?download=1'
    with geturl(uri)as res: raw=res.read(limit+1)
    assert len(raw)==r['size'] and 'md5:'+hashlib.md5(raw).hexdigest()==r['checksum']
    file.write_bytes(raw)
 assert 'md5:'+hashlib.md5(file.read_bytes()).hexdigest()==r['checksum']
 return file
def arch(id,name):
 return zipfile.ZipFile(artifact(id,name))
id=15754300
def dfz(z,ext,**args):
 a=arch(id,z+' Data.zip')
 fn,=[k for k in a.namelist() if k.endswith(ext)]
 return pd.read_csv(io.BytesIO(a.read(fn)),**args)
def tailinfo():
 file=next(o for o in manifest(id)['files']if 'XRD' in o['key'])
 def partial(a,b):
    req=request.Request(file['links']['self'],headers={'Range':f'bytes={a}-{b}','User-Agent':'P5-public-archive-audit'})
    assert 0<=a<=b and b-a<27000000
    with request.urlopen(req,timeout=22)as x:
        assert x.status==206 and x.headers['Content-Range'].startswith('bytes '+str(a)+'-')
        data=x.read(b-a+1)
        assert len(data)==b-a+1
        return data
 tail=partial(file['size']-131072,file['size']-1)
 import struct
 locations=[]
 for mark in re.finditer(b'PK\x01\x02',tail):
    pos=mark.start()
    _,_,_,ctype,_,_,crc,clen,ulen,n,_,_,_,_,_,offset=struct.unpack_from('<HHHHHHIIIHHHHHII',tail,pos+4)
    k=tail[pos+46:pos+46+n].decode('utf8','replace')
    if k.endswith('.xy'):locations.append((k,offset,clen,ulen,ctype,crc))
 return locations,partial
def traces():
  info,part=tailinfo()
  info.sort(key=lambda k:k[1])
  assert len(info)==342
  for j in range(0,len(info),52):
    block=info[j:j+52]
    start=block[0][1]
    last=block[-1][1]+block[-1][2]+150
    cache=vault/f'xrd-10669-{j}.chunk'
    if not cache.exists():cache.write_bytes(part(start,last))
    rt=cache.read_bytes()
    for k,offset,clen,ulen,ctype,crc in block:
       loc=offset-start
       assert rt[loc:loc+4]==b'PK\x03\x04'
       n,extra=struct.unpack_from('<HH',rt,loc+26)
       assert rt[loc+30:loc+30+n].decode()==k
       content=rt[loc+30+n+extra:loc+30+n+extra+clen]
       raw=zlib.decompress(content,-15)if ctype==8 else content
       assert len(raw)==ulen and zlib.crc32(raw)==crc
       yield int(k.split('/')[-1].split('-')[1]),raw

def digest(b):
 return hashlib.sha256(b).hexdigest()


def numeric(frame):
 return frame.apply(lambda x:pd.to_numeric(x.astype(str).str.replace(',','.',regex=False),errors='raise'))


def keys(c,places):
 a=c.to_numpy(float)
 assert a.shape[0]>0 and np.isfinite(a).all()and(a>=0).all()
 assert abs(a.sum(axis=1)-100).max()<.51
 return np.unique(np.round(a/a.sum(1,keepdims=True),places),axis=0).shape[0]


def oxide():
 coords=dfz('HTTS','coordinates.csv',index_col=0)
 chem=dfz('EDX','metals.csv',sep=';')
 targets=dfz('HTTS','Resistivity.csv',sep=';')
 uid=coords.index.to_list()
 assert uid==list(range(342))
 assert len(coords.drop_duplicates())==342
 assert np.array_equal(chem[['x','y']].values,coords[['x','y']].values)
 assert np.array_equal(targets[['x','y']].values,np.repeat(coords[['x','y']].values,30,axis=0))
 assert pd.to_datetime(targets.time,format='mixed').is_monotonic_increasing
 assert targets.time.is_unique and targets.iloc[:,0].is_unique
 info=json.loads(arch(id,'HTTS Data.zip').read('HTTS Data/metadata.json'))
 assert int(info['sample id'])==10669 and info['experiment mode']=='RT' and not info['aborted']
 basis=numeric(chem[['Co','Ni','La']])
 valid=(basis>=0).all(axis=1)
 check_basis=basis[valid]
 assert valid.sum()>=132
 assert (basis.sum(axis=1)-100).abs().max()<.51
 power=numeric(targets.iloc[:,4:])
 assert power.shape==(10260,4) and np.isfinite(power).all().all()
 assert '0010669' in arch(id,'EDX Data.zip').read('EDX Data/EDX_Results.txt').decode('latin1')[:226]
 coords_hash=digest(coords.to_csv(lineterminator='\n').encode())
 ids=[]
 angles=set()
 profiles={}
 for site,raw in traces():
    assert f'0010669-{site:03d}-'.encode()in raw[:194]
    values=np.loadtxt(io.BytesIO(raw),skiprows=1)
    assert values.shape==(6953,2) and np.isfinite(values).all() and np.ptp(values[:,1])>0
    assert (np.diff(values[:,0])>0).all()
    angles.add(digest(values[:,0].astype('<f8').tobytes()))
    ids.append(site)
    profiles[str(site)]=digest(raw)
 assert sorted(ids)==uid and len(angles)==1
 bad=(power['R']<=0).to_numpy().reshape(342,30)
 return dict(key='La-Co-Ni-O',doi='10.5281/zenodo.15754300',tariff='32 attempts per arm, only in a later approved study',
    n=342,negative_fraction_sites=int((~valid).sum()),physical_composition_count=int(valid.sum()),coordinate_sha256=coords_hash,keys_0p1_at_pct=keys(check_basis,3),keys_1_at_pct=keys(check_basis,2),
    stages='XRD 10669-000 to 10669-341 at 0-based HTTS coordinates. Co/Ni/La in metal-normalized at.%, not measured O. Confirm MA ordering and campaign settings before scoring.',
    stimulus='Four point resistance R and thin-film resistivity derived from thickness, room temperature, 30 rows per site. Verify units, error convention, grouping and endpoint before replay.',
    xrd=dict(count=len(ids),bins=6953,axis_sha256=sorted(angles)[0],file_hashes=profiles),
    custody='Checked each .xy member via central directory and CRC32, plus individual SHA-256. Did not fetch the full raw-frame archive.',
    observations=len(targets),timed_sites=342,nonpositive_R_rows=int(bad.sum()),
    all_positive_sites=int((~bad.any(axis=1)).sum()),no_positive_R_sites=int(bad.all(axis=1).sum()),
    sdc='Electrocatalysis traces reference sample 10671. No cross-object join authorized.')


def noble():
 i=17525327
 coords=pd.read_csv(artifact(i,'Coordinates.csv'),index_col=0)
 assert len(coords.drop_duplicates())==342 and list(coords.index)==list(range(1,343))
 records=[]
 with arch(i,'XRD dataset.zip')as zipx,arch(i,'EDX dataset.zip')as zipc,arch(i,'HER Activity data.zip')as zipr:
    for path in sorted(zipx.namelist()):
        names=path.split('_')[0]
        composition=pd.read_csv(io.BytesIO(zipc.read(names+'_EDX.csv')),index_col=0)
        label,=[k for k in zipr.namelist()if k.startswith(names+'_')]
        response=pd.read_csv(io.BytesIO(zipr.read(label)),index_col=0)
        data=pd.read_csv(io.BytesIO(zipx.read(path)),index_col=0)
        data.columns=data.columns.astype(int)
        assert data.columns.equals(composition.index) and coords.index.equals(composition.index)
        assert data.index.is_monotonic_increasing and data.index.is_unique
        assert np.isfinite(data.to_numpy()).all() and np.all(np.ptp(data.to_numpy(),axis=0)>0)
        assert response.index.is_unique and response.index.isin(coords.index).all()and response.shape[1]==1
        assert np.isfinite(response.to_numpy()).all() and set(names.split('-'))==set(composition.columns)
        records.append(dict(key=names,doi='10.5281/zenodo.17525327',n=len(composition),
            keys_0p1_at_pct=keys(composition,3),keys_1_at_pct=keys(composition,2),
            xrd=dict(count=len(data.columns),bins=len(data),angle_range=[float(data.index.min()),float(data.index.max())]),
            endpoint='Reported mean HER current density at −0.2 V vs RHE. Confirm current units and ranking convention before use.',
            observed=len(response),absent=len(composition)-len(response),
            linkage='By library name and one-based MA. Check copy, orientation, registration, noise exclusions and event custody. Avoid model-imputed XPS.'))
 return records


def main():
 result=dict(scope='Masked coverage and instrument sign audit. No search, no ranking of sites and no optimizer trials. All sites retained.',
       budget=32,threshold=132,real_data=True,libraries=[oxide(),*noble()],releases=[])
 for i in (15754300,17525327):
    meta=manifest(i)
    files=[]
    for entry in meta['files']:
        name=entry['key']
        if name.startswith(('XRD ','HTTS ','Coordinates','EDX ','HER ')):
            files.append(dict(name=name,size=entry['size'],md5=entry['checksum'],
                    sha256=digest(artifact(i,name).read_bytes())if entry['size']<90000000 else None))
    result['releases'].append(dict(doi='10.5281/zenodo.'+str(i),date=meta['metadata']['publication_date'],
      title=meta['metadata']['title'],license=meta['metadata']['license']['id'],files=files))
 buf=(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
 file=HERE/'inventory.json'
 if file.exists():
    assert file.read_bytes()==buf,'Archive changed; create a new audit'
 else:file.write_bytes(buf)
 for row in result['libraries']:
    print(row['key'],row['keys_0p1_at_pct'],row['xrd']['count'],row.get('observed',row.get('observations')),row['keys_1_at_pct'])
 a=result['libraries'][0]
 print('QC',a['nonpositive_R_rows'],a['all_positive_sites'],a['no_positive_R_sites'],digest(buf))


if __name__=='__main__':
 main()
