"""Executable scoring addendum. Resolves a missing import and sign labels, before reading any paths.

score.py enumerates all unordered pairs in arm order, while its evidence query
requires J-RB, S-R and aligned-minus-shift. Reverse these five input tuples
before taking differences. Leave every endpoint, draw and interval unchanged.
"""
from pathlib import Path
import json
from generate import ARMS, check, sha, MAPS
import itertools

ROOT=Path(__file__).resolve().parent
PREFERRED={'J-RB','S-R','B-B_shift','S-S_shift','J-J_shift'}


def build():
    source=(ROOT/'score.py').read_text(encoding='utf8')
    anchor="        if ref.endswith('_shift') and arm in ('R','RB'):"
    check(source.count(anchor)==1,'changed contrast code')
    replacement="""        if ref+'-'+arm in PREFERRED or (ref.endswith('_shift') and arm in ('R','RB')):"""
    from generate import fingerprint
    scope={'fingerprint':fingerprint,'__name__':'registered_score','__file__':str(ROOT/'score.py'),'PREFERRED':PREFERRED}
    exec(compile(source.replace(anchor,replacement),'score.py','exec'),scope)
    contrasts=set()
    for ref,arm in itertools.combinations(ARMS,2):
        if ref+'-'+arm in PREFERRED or (ref.endswith('_shift') and arm in ('R','RB')):
            ref,arm=arm,ref
        contrasts.add(arm+'-'+ref)
    check(len(contrasts)==36 and PREFERRED<=contrasts,'contrast count')
    return scope['analyze']


if __name__=='__main__':
    plan=json.loads((ROOT/'registration.json').read_bytes())
    check(sha(ROOT/'score.py')==plan['source']['replication/score.py'],'registered score')
    check(sha(ROOT/'registration.json')==json.loads((ROOT/'seal.json').read_bytes())['registration'],'registration')
    build()(ROOT,ROOT)
