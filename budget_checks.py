"""Campaign cost and mask checks, outcome-free. The future executor must pass this guard."""
from pathlib import Path
import hashlib
import json
from scale.account import CompositionAccount,canonical


here=Path(__file__).resolve().parent
record=here/'scale'


def require(hint,name):
    if not hint:
        raise ValueError(name)


def reject(err,func,*args):
    try:
        func(*args)
    except err:
        return
    raise ValueError('Expected rejection: '+func.__name__)


def audit():
    data=json.loads((record/'composition-price.json').read_bytes())
    audit=json.loads((record/'inventory.json').read_bytes())
    require(audit['policy_sha256']==hashlib.sha256((record/'composition-price.json').read_bytes()).hexdigest(),'tariff')
    require(data['matched_starts']==20 and data['adaptive_attempts']==24 and data['distinct_attempts']==32,'budget')
    expected=['C','B','S','J','B_shift','S_shift','J_shift']
    require(expected==data['arms'],'methods altered')
    primary=audit['custodian_checks'][0]
    require(primary['total_positions']==sum(row['positions']for row in primary['accessions']),'position count')
    require(sum(primary['representatives_per_accession'].values())==primary['provisional_keys'],'recipe receipt')
    require(primary['provisional_keys']+primary['excess_positions']==primary['total_positions'],'duplicates')
    require(primary['provisional_keys']>3*44-1,'provisional size')
    require(primary['distinct_key_limit_if_temperature_fixed']<132,'temperature audit needs revision')
    require(audit['results_consulted'] is False,
            'selection must be blind')

    # Accounting probes use anonymous tokens only. No composition or characterization returns.
    for arm in expected:
        tracker=CompositionAccount()
        reject(PermissionError,tracker.characterize,0,100,('XRD',))
        for rank in range(32):
            opaque=100+rank
            tracker.acquire(rank,opaque)
            reject(ValueError,tracker.acquire,rank,opaque+100)
            reject(PermissionError,tracker.characterize,rank,opaque+1,('XRD',))
            if arm!='C':
                tracker.characterize(rank,opaque,('XRD',))
                tracker.characterize(rank,opaque,('XRD','Raman','optical'))
                tracker.characterize(rank,opaque,('second view',))
            require(tracker.spent==rank+1,'channel debit')
        reject(ValueError,tracker.acquire,32,144)
        require(tracker.closed(),'different arm bills')
    require(canonical(['Ba','Cu','S'],[1,2,2],3)==canonical(['S','Cu','Ba'],[40,40,20],3),
            'axes and normalization')
    require(not audit['measurements'],'no replay allocation for eligibility')
    print('Seven arms: 8 + 24 = 32 units each. One, many or no characterizations cost the same.')
    print('Verified access restrictions, replacement guards, no surcharge, no hidden site access and candidate counts.')


if __name__=='__main__':
    audit()
