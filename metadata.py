"""Reproduce an outcome-free check of HTEM documentation, never the sample API."""
from pathlib import Path
import argparse
import json
import hashlib
from urllib.request import Request, urlopen

folder=Path(__file__).resolve().parent
repository='NatLabRockies/htem-api-examples'
revision='ae90c4d3c7e884ab668f29ca06e1f5a684c5cef7'
files=['README.md','lib/sample.py','lib/library.py']


def retrieve():
    results={}
    for path in files:
        url=f'https://raw.githubusercontent.com/{repository}/{revision}/{path}'
        with urlopen(Request(url,headers={'User-Agent':'P5 HTEM metadata check'}),timeout=20) as resp:
            data=resp.read()
        source=data.decode('utf8')
        expected={
            'README.md':['44','XRD','conductivity'],
            'lib/sample.py':['xrd_angle','xrd_intensity'],
            'lib/library.py':['sample_ids','xrd_intensity']
        }[path]
        if any(k not in source for k in expected):
            raise ValueError(path)
        results[path]=dict(url=url,sha256=hashlib.sha256(data).hexdigest(),markers=expected)
    return results


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true')
    dest=folder/'metadata.json'
    evidence=retrieve()
    if ap.parse_args().check:
        if evidence!=json.loads(dest.read_bytes()):
            raise ValueError('Receipt differs')
    else:
        with dest.open('xb') as f:
            f.write((json.dumps(evidence,indent=2)+'\n').encode())
    print('Checked three public source files. Zero sample requests.')
