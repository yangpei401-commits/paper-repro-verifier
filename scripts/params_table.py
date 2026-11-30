"""Build the parameter table: every knob the run depends on, with its provenance.

Rules enforced here:
  * every entry has a class in {paper_stated, code_inferred, assumed};
  * paper_stated and code_inferred entries must carry an anchor;
  * a conflict between the paper and the code is recorded, never averaged.
"""
import argparse
import json
import os
import sys

CLASSES = {'paper_stated', 'code_inferred', 'assumed'}


def load(path):
    if path and os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return {}


def parse_override(spec):
    out = {}
    for item in spec or []:
        if '=' not in item:
            raise SystemExit('override must be key=value: %r' % item)
        k, v = item.split('=', 1)
        try:
            v = float(v)
        except ValueError:
            pass
        out[k.strip()] = v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--claims', default=None)
    ap.add_argument('--params', default=None, help='existing params.json to validate/extend')
    ap.add_argument('--override', action='append', default=[],
                    help='key=value for a value you chose (class=assumed)')
    ap.add_argument('--seed-from', default=None,
                    help='path to a source file where a value is the code default')
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()

    out = a.out or os.path.join(a.work, 'params.json')
    doc = load(a.params) or {'case_id': None, 'params': []}
    params = doc.setdefault('params', [])
    have = {p['name'] for p in params}

    for k, v in parse_override(a.override).items():
        if k in have:
            continue
        params.append({'name': k, 'value': v, 'class': 'assumed',
                       'anchor': None,
                       'justification': 'passed on the command line for this run'})

    problems = []
    for p in params:
        if p.get('class') not in CLASSES:
            problems.append('%s: class %r not in %s' % (p.get('name'), p.get('class'), CLASSES))
        if p.get('class') in ('paper_stated', 'code_inferred') and not p.get('anchor'):
            problems.append('%s: %s requires an anchor' % (p.get('name'), p.get('class')))
        if 'conflict' in p:
            if p['conflict'].get('value') is None or not p['conflict'].get('anchor'):
                problems.append('%s: conflict needs value and anchor' % p.get('name'))
            if p['conflict'].get('value') == p.get('value'):
                problems.append('%s: conflict records the same value twice' % p.get('name'))

    doc['problems'] = problems
    doc['counts'] = {c: sum(1 for p in params if p.get('class') == c) for c in sorted(CLASSES)}
    os.makedirs(a.work, exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print('params: %d entries %s -> %s' % (len(params), doc['counts'], out))
    for p in problems:
        print('  PROBLEM', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
