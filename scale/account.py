"""Composition-only cost rule for the scale-up. The first replay stays immutable."""
from pathlib import Path
import hashlib
import json
import math
from dataclasses import dataclass,field

tariff=Path(__file__).with_name('composition-price.json')


def canonical(symbols,amounts,places):
    """One key per normalized measured recipe. Threshold is a reporting rule, not accuracy."""
    if len(amounts)!=len(symbols) or len(set(symbols))!=len(symbols):
        raise ValueError('Ambiguous channels')
    if not all(type(a)in (float,int)and math.isfinite(a)and a>=0 for a in amounts):
        raise ValueError('Nonphysical concentration')
    from decimal import Decimal,ROUND_HALF_EVEN
    frac=list(map(lambda v:Decimal(str(v)),amounts))
    total=sum(frac)
    if total<=0:
        raise ValueError('empty composition')
    quantum=Decimal(1).scaleb(-places)
    pairs=sorted((element,str((amount/total).quantize(quantum,rounding=ROUND_HALF_EVEN)))
                 for element,amount in zip(symbols,frac))
    return tuple((e,v)for e,v in pairs if Decimal(v)>0)


@dataclass
class CompositionAccount:
    """One account per policy and start. A measurement channel cannot enable a new site."""
    attempts:dict=field(default_factory=dict,init=False)
    events:list=field(default_factory=list,init=False)

    def __post_init__(self):
        info=json.loads(tariff.read_bytes())
        self.limit=info['distinct_attempts']
        self.initial=info['starts']
        if self.limit!=32 or self.initial!=8 or info['new_composition']!=1 or info['same_composition_channels']!=0:
            raise ValueError('Scale lock changed')

    @property
    def spent(self):
        return len(self.attempts)

    def acquire(self,key,opaque_id):
        if key in self.attempts:
            raise ValueError('Duplicate recipe or substitution')
        if self.spent>=self.limit:
            raise ValueError('No composition remaining')
        self.attempts[key]=opaque_id
        self.events.append((self.spent,opaque_id,'committed',1))

    def characterize(self,key,opaque_id,channels):
        if key not in self.attempts or self.attempts[key]!=opaque_id:
            raise PermissionError('Blocked unpaid or substitute specimen')
        if not channels or any(not isinstance(t,str)or not t.strip() for t in channels):
            raise ValueError('Specify an archival characterization request')
        self.events.append((self.spent,opaque_id,tuple(channels),0))
        return 0

    def closed(self):
        return self.spent==self.limit and sum(event[3]for event in self.events)==self.spent
