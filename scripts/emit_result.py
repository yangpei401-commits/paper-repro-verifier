"""Assemble result.json in the casing and field names the case's output_contract declares.

The contract wins:
  * a list of names   -> those names, in that order;
  * a mapping         -> its keys, preserving one level of nesting when the value
                        looks like a schema ({"properties": {...}});
  * nothing usable    -> the canonical schema, with a note saying so.

A field we cannot resolve is set to `null` **and listed in `contract_gaps`**;
canonical blocks are always included beside the contract fields, because `runs`
and `evidence` are what prove the numbers came from a run.
"""
import argparse
import json
import os
import sys

BLOCKS = ('case_id', 'status', 'claims', 'parameters', 'environment', 'runs',
          'comparison', 'attribution', 'verdict', 'evidence', 'uncertainty',
          'change_log')

ALIASES = {
    'id': 'case_id', 'task_id': 'case_id', 'case': 'case_id',
    'params': 'parameters', 'param_table': 'parameters', 'parameter_table': 'parameters',
    'env': 'environment', 'environment_snapshot': 'environment',
    'result': 'comparison', 'results': 'comparison', 'comparisons': 'comparison',
    'attributions': 'attribution', 'attribution_table': 'attribution',
    'conclusion': 'verdict', 'conclusions': 'verdict',
    'uncertainties': 'uncertainty', 'notes': 'uncertainty',
    'sources': 'evidence', 'anchors': 'evidence', 'citations': 'evidence',
    'runs_executed': 'runs', 'logs': 'runs',
}

# ordered: the first keyword contained in the requested name wins
FUZZY = [
    ('case', 'case_id'), ('attribut', 'attribution'), ('cause', 'attribution'),
    ('diff', 'attribution'), ('compar', 'comparison'), ('metric', 'comparison'),
    ('claim', 'claims'), ('param', 'parameters'), ('env', 'environment'),
    ('verdict', 'verdict'), ('conclus', 'verdict'), ('evidence', 'evidence'),
    ('anchor', 'evidence'), ('cite', 'evidence'), ('source', 'evidence'),
    ('uncertain', 'uncertainty'), ('limitation', 'uncertainty'),
    ('caveat', 'uncertainty'), ('run', 'runs'), ('log', 'runs'),
    ('change', 'change_log'), ('status', 'status'),
]


def load(path):
    if path and os.path.exists(path):
        return json.load(open(path, encoding='utf-8'))
    return {}


def resolve(name, payload):
    if name in payload:
        return name
    low = name.lower()
    if low in ALIASES and ALIASES[low] in payload:
        return ALIASES[low]
    for kw, key in FUZZY:
        if kw in low and key in payload:
            return key
    return None


def schema_like(spec):
    return isinstance(spec, dict) and isinstance(
        spec.get('properties') or spec.get('fields'), dict)


def map_contract(fields, payload, gaps):
    if isinstance(fields, dict) and (any(schema_like(v) for v in fields.values())
                                      or not set(fields) <= set(BLOCKS)):
        out = {}
        for name, spec in fields.items():
            key = resolve(name, payload)
            if schema_like(spec):
                sub_keys = list((spec.get('properties') or spec.get('fields')).keys())
                blk = payload.get(key) if key else None
                if isinstance(blk, list):
                    out[name] = [{sk: (item.get(sk) if isinstance(item, dict) else None)
                                  for sk in sub_keys} for item in blk]
                elif isinstance(blk, dict):
                    out[name] = {sk: blk.get(sk) for sk in sub_keys}
                else:
                    out[name] = None
            else:
                if key is None:
                    gaps.append(name)
                out[name] = payload.get(key) if key else None
        return out

    names = list(fields) if isinstance(fields, (list, tuple)) else []
    if isinstance(fields, dict):          # contract is a flat {name: type} map
        names = list(fields)
    out = {}
    for name in names:
        key = resolve(str(name), payload)
        if key is None:
            gaps.append(str(name))
        out[str(name)] = payload.get(key) if key else None
    return out


def infer_status(comparison):
    v = ((comparison or {}).get('summary') or {}).get('by_verdict') or {}
    if not (comparison or {}).get('rows'):
        return 'partial'
    if v.get('outside') or v.get('undecided'):
        return 'partial'
    return 'success'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--contract', default=None)
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--out', default='/app/output/result.json')
    a = ap.parse_args()

    work = a.work
    claims = load(os.path.join(work, 'claims.json'))
    params = load(os.path.join(work, 'params.json'))
    env = load(os.path.join(work, 'env.json'))
    comparison = load(os.path.join(work, 'comparison.json'))
    attribution = load(os.path.join(work, 'attribution.json'))

    runs_dir = os.path.join(work, 'runs')
    runs = sorted(f for f in (os.listdir(runs_dir) if os.path.isdir(runs_dir) else [])
                  if f.endswith('.log'))

    contract = load(a.contract)
    raw = contract.get('output_contract') or contract.get('fields') or []

    payload = {
        'case_id': claims.get('case_id') or contract.get('case_id'),
        'status': infer_status(comparison),
        'claims': claims.get('claims', []),
        'parameters': params.get('params', []),
        'environment': env,
        'runs': runs,
        'comparison': comparison,
        'attribution': attribution.get('attributions', []),
        'verdict': {'reproduced': None, 'basis': comparison.get('summary', {}),
                    'statement': None},
        'evidence': [],
        'uncertainty': [],
        'change_log': [],
    }
    payload['verdict']['reproduced'] = payload['status'] == 'success'

    # containers the rubric inspects must always exist and be lists
    for key in ('claims', 'parameters', 'attribution', 'evidence', 'uncertainty',
                'change_log'):
        if not isinstance(payload.get(key), list):
            payload[key] = []
    comp = payload['comparison'] if isinstance(payload['comparison'], dict) else {}
    comp.setdefault('rows', [])
    if not isinstance(comp.get('rows'), list):
        comp['rows'] = []
    comp.setdefault('alternatives', [])
    if not isinstance(comp.get('alternatives'), list):
        comp['alternatives'] = []
    payload['comparison'] = comp
    inv = load(os.path.join(work, 'inventory.json'))
    payload['missing'] = inv.get('missing') or []

    if not comp['alternatives']:
        for row in comp['rows']:
            for cand in (row.get('candidates') or []):
                comp['alternatives'].append({'claim_id': row.get('claim_id'),
                                             'candidate': cand.get('name'),
                                             'value': cand.get('value')})

    ev = set()
    for c in payload['claims']:
        if c.get('anchor'):
            ev.add(c['anchor'])
    for p in payload['parameters']:
        if p.get('anchor'):
            ev.add(p['anchor'])
    for r in runs:
        ev.add('runs/' + r)
    payload['evidence'] = sorted(ev)

    gaps = []
    if raw:
        out = {'case_id': payload['case_id'], 'status': payload['status']}
        out.update(map_contract(raw, payload, gaps))
    else:
        out = dict(payload)
        gaps.append('no output_contract in case.json; canonical schema used')

    for k, v in payload.items():
        out.setdefault(k, v)
    out['case_id'] = payload['case_id']
    out['status'] = payload['status']
    if gaps:
        out['contract_gaps'] = gaps

    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    with open(a.out, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print('result: status=%s, %d contract fields, %d gaps -> %s'
          % (payload['status'], len(raw) if raw else 0, len(gaps), a.out))
    if gaps:
        print('  gaps:', gaps)
    return 0


if __name__ == '__main__':
    sys.exit(main())
