"""The gate has to be shown to fail, not assumed to fail.

Four fixtures: one that must pass, three that must be rejected. Each is written
to a temp directory and fed to scripts/selfcheck.py; the test asserts the exit
code. Plus one structural check that emit_result preserves a nested contract.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SELFCHECK = os.path.join(SKILL, 'scripts', 'selfcheck.py')
EMIT = os.path.join(SKILL, 'scripts', 'emit_result.py')
MINIMAL = os.path.join(SKILL, 'scripts', 'emit_minimal.py')

CONTRACT = {'case_id': 'gate-test',
            'output_contract': ['case_id', 'status', 'claims', 'comparison',
                                'attribution', 'verdict']}

BASE = {
    'case_id': 'gate-test',
    'status': 'partial',
    'claims': [{'id': 'C1', 'quantity': 'k', 'value': 0.0427,
                'anchor': 'Table 1 row A', 'checkable': True}],
    'parameters': [],
    'environment': {'python': '3.12.14'},
    'runs': ['runs/C1.log'],
    'comparison': {'tolerance_declared_before_run': True,
                   'rows': [{'claim_id': 'C1', 'reported': 0.0427,
                             'reproduced': 0.0430, 'tolerance': {'abs': 1e-4},
                             'verdict': 'outside'}],
                   'summary': {'by_verdict': {'outside': 1}}},
    'attribution': [{'claim_id': 'C1', 'cause': 'implementation',
                     'experiment': 'rerun with the stated step', 'supports': True}],
    'verdict': {'reproduced': False, 'statement': 'not reproduced'},
    'evidence': ['Table 1 row A'],
    'uncertainty': [],
    'change_log': [],
}

CASES = [
    ('good result passes', BASE, 0),
    ('claim without an anchor is rejected',
     {**BASE, 'claims': [{**BASE['claims'][0], 'anchor': None}]}, 1),
    ('outside claim without attribution is rejected',
     {**BASE, 'attribution': []}, 1),
    ('missing contract field is rejected',
     {k: v for k, v in BASE.items() if k != 'comparison'}, 1),
]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def main():
    fails = 0
    tmp = os.path.join(HERE, 'gatework')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    try:
        contract_path = os.path.join(tmp, 'case.json')
        json.dump(CONTRACT, open(contract_path, 'w'))

        for name, doc, expected in CASES:
            path = os.path.join(tmp, 'result.json')
            json.dump(doc, open(path, 'w'))
            rc, out = run([sys.executable, SELFCHECK, '--result', path,
                           '--contract', contract_path])
            ok = (rc == expected)
            print('%-46s %s (exit %d, expected %d)' % (name, 'PASS' if ok else 'FAIL', rc, expected))
            if not ok:
                fails += 1
                print('   ', out.splitlines()[-1] if out else '')

        # structural: a nested contract keeps its shape
        work = os.path.join(tmp, 'work')
        os.makedirs(os.path.join(work, 'runs'))
        json.dump({'case_id': 'gate-test', 'claims': BASE['claims']},
                  open(os.path.join(work, 'claims.json'), 'w'))
        json.dump({'rows': [], 'summary': {'by_verdict': {}}},
                  open(os.path.join(work, 'comparison.json'), 'w'))
        nested = {'case_id': 'gate-test',
                  'output_contract': {'claims': {'properties': {'id': None, 'anchor': None}},
                                      'verdict': {'type': 'object'}}}
        nested_path = os.path.join(tmp, 'nested.json')
        json.dump(nested, open(nested_path, 'w'))
        out_path = os.path.join(tmp, 'nested_result.json')
        rc, out = run([sys.executable, EMIT, '--contract', nested_path,
                       '--work', work, '--out', out_path])
        r = json.load(open(out_path))
        ok = (rc == 0 and isinstance(r.get('claims'), list) and r['claims']
              and set(r['claims'][0]) == {'id', 'anchor'}
              and r['claims'][0]['anchor'] == 'Table 1 row A' and 'verdict' in r)
        print('%-46s %s' % ('nested contract keeps its shape', 'PASS' if ok else 'FAIL'))
        if not ok:
            fails += 1
            print('    got', json.dumps(r)[:200])
        # idempotency: the same inputs must give a byte-identical result
        work2 = os.path.join(tmp, 'work_idem')
        os.makedirs(os.path.join(work2, 'runs'), exist_ok=True)
        json.dump({'case_id': 'gate-test', 'claims': BASE['claims']},
                  open(os.path.join(work2, 'claims.json'), 'w'))
        json.dump({'rows': BASE['comparison']['rows'],
                   'summary': {'by_verdict': {'outside': 1}}},
                  open(os.path.join(work2, 'comparison.json'), 'w'))
        json.dump({'attributions': BASE['attribution']},
                  open(os.path.join(work2, 'attribution.json'), 'w'))
        outs = []
        for i in (1, 2):
            path = os.path.join(tmp, 'idem_%d.json' % i)
            rc, out = run([sys.executable, EMIT, '--contract', contract_path,
                           '--work', work2, '--out', path])
            outs.append(open(path, encoding='utf-8').read())
        # the floor: an empty work directory must still yield a contract-valid result
        empty = os.path.join(tmp, 'work_empty')
        os.makedirs(empty, exist_ok=True)
        floor_path = os.path.join(tmp, 'floor.json')
        rc, out = run([sys.executable, MINIMAL, '--contract', contract_path,
                       '--work', empty, '--out', floor_path,
                       '--reason', 'nothing ran'])
        r = json.load(open(floor_path)) if os.path.exists(floor_path) else {}
        ok = (rc == 0 and r.get('status') == 'partial'
              and isinstance(r.get('claims'), list) and isinstance(r.get('attribution'), list)
              and isinstance((r.get('comparison') or {}).get('rows'), list)
              and isinstance((r.get('comparison') or {}).get('alternatives'), list)
              and r.get('case_id') == 'gate-test')
        print('%-46s %s' % ('empty work dir still yields a result', 'PASS' if ok else 'FAIL'))
        if not ok:
            fails += 1
            print('    got', json.dumps(r)[:200])
        rc2, out2 = run([sys.executable, SELFCHECK, '--result', floor_path,
                         '--contract', contract_path])
        ok2 = rc2 in (0, 1)
        print('%-46s %s (exit %d)' % ('floor result is parseable by the gate',
                                      'PASS' if ok2 else 'FAIL', rc2))
        if not ok2:
            fails += 1

        # documentation drift: every script path named in the docs must exist
        import re
        missing_docs = []
        for doc in ('SKILL.md', 'QUICKSTART.md', 'README.md'):
            text = open(os.path.join(SKILL, doc), encoding='utf-8').read()
            for ref in set(re.findall(r'scripts/[a-z_]+\.py', text)):
                if not os.path.exists(os.path.join(SKILL, ref)):
                    missing_docs.append('%s -> %s' % (doc, ref))
        print('%-46s %s' % ('documented script paths exist',
                            'PASS' if not missing_docs else 'FAIL'))
        if missing_docs:
            fails += 1
            print('   ', missing_docs)

        same = outs[0] == outs[1]
        print('%-46s %s' % ('repeated emission is identical', 'PASS' if same else 'FAIL'))
        if not same:
            fails += 1

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    print('TESTS PASSED' if fails == 0 else '%d TEST(S) FAILED' % fails)
    return 0 if fails == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
