"""Check the Locust replay against the frozen local validation, offline."""
from pathlib import Path
import csv
import gzip
import json
import math
from generate import sha
from check import check, verify

M = Path(__file__).resolve().parent
R = M / 'locust'


def histories(root):
    with gzip.open(root / 'paths.json.gz', 'rt', encoding='utf8') as file:
        return json.load(file)


def compare():
    verify()
    receipt = json.loads((R / 'receipt.json').read_bytes())
    check(receipt['freeze_sha256'] == sha(M / 'freeze.json'), 'worker lock')
    check(receipt['outputs']['paths.json.gz'] == sha(R / 'paths.json.gz'), 'Locust log')
    plan = json.loads((M / 'registration.json').read_bytes())['job']
    check(set(receipt['outputs']) == set(plan['outputs']), 'job inventory')
    local, remote = histories(M), histories(R)
    check(len(local) == len(remote) == 700, 'history count')
    count = 0
    for x, y in zip(local, remote, strict=True):
        for key in ('library', 'start', 'arm', 'blocks', 'spent', 'nominees'):
            check(x[key] == y[key], 'run mismatch: ' + key)
        for a, b in zip(x['actions'], y['actions'], strict=True):
            check(a['site'] == b['site'] and a['credits'] == b['credits'], 'purchase')
            check(a['released'] == b['released'], 'profile timing')
            count += 1
    check(count == 22400, 'attempt count')
    for name in ('pairs.csv', 'effects.csv'):
        check(sha(M / name) == receipt['score_sha256'][name], name)
    print(f"Slurm {receipt['slurm_job_id']}: {count} purchases and 1400 nominees match.")


def compare_reports(scored):
    """Compare all report tables from the separately rescored cluster output."""
    error = {}
    for path in sorted(M.glob('*.csv')):
        with path.open(encoding='utf8') as a, (scored / path.name).open(encoding='utf8') as b:
            left, right = csv.DictReader(a), csv.DictReader(b)
            check(left.fieldnames == right.fieldnames, path.name)
            worst = 0.
            for r, t in zip(left, right, strict=True):
                for key, value in r.items():
                    if value != t[key]:
                        delta = abs(float(value) - float(t[key]))
                        check(math.isfinite(delta), key)
                        worst = max(worst, delta)
            error[path.name] = worst
    return error


if __name__ == '__main__':
    compare()
