"""Supplement the frozen confirmation review with its requested custody records only."""
import sys
from gates_stage import campaign, assess, home, read, run


def dispatch(tag,invoke):
    if tag!='clearance':
        return campaign(tag,invoke)
    folder=home/'gated'
    study=read(folder/'5/evidence.json')
    study['custody_addendum']=read(folder/'clearance.json')
    study['audit_history']=dict(
        before=read(home/'records/learn5-analysis-2.json')['result']['scientific_conclusion'],
        request=read(home/'records/learn5-review-1.json')['result']['requested_changes'],
        disposition=read(home/'records/learn5-review-2.json')['result']['verdict'])
    return assess(invoke,tag,
        'Resolve only the audit hold identified by the v3 reviewer. Original records were preserved. Assess the execution-condition change on the added verified numerical custody, matched harm and archived forecasts. Does the original stopping rule permit reporting the fifth search estimates? Give a final concise five-round judgment about scientific adaptation and search benefit. No new data or experiment, no retrospective policy edits. Keep only defensible claims and state the limits of replay evidence.',
        study)


if __name__=='__main__':
    import plan
    plan.run=dispatch
    plan.main('clearance')
