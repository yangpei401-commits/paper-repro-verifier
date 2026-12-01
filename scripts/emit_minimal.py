"""Emit a contract-valid result from whatever exists in the work directory.

This is the floor. If a step crashed, a file is missing, or the budget ran out,
this script still writes a `result.json` that fills every contract field it can
and marks the rest honestly. A case must never hand in nothing.

    python scripts/emit_minimal.py --contract /input/case.json \
        --work /app/work --out /app/output/result.json --reason "compare.py failed"
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from emit_result import BLOCKS, infer_status, map_contract  # noqa: E402


def load(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def normalise(comparison, attribution, claims, params):
    """Every block the rubric looks at is present and has the right container type."""
    c = comparison if isinstance(comparison, dict) else {}
    c.setdefault('rows', [])
    if not isinstance(c.get('rows'), list):
        c['rows'] = []
    c.setdefault('alternatives', [])
    if not isinstance(c.get('alternatives'), list):
        c['alternatives'] = []
    c.setdefault('tolerance_declared_before_run', None)
    c.setdefault('summary', (comparison or {}).get('summary') or
                 {'rows': len(c['rows']), 'by_verdict': {}})
    a = attribution if isinstance(attribution, list) else []
    cl = claims if isinstance(claims, list) else []
    pa = params if isinstance(params, list) else []
    return c, a, cl, pa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--contract', default=None)
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--out', default='/app/output/result.json')
    ap.add_argument('--reason', default='a step did not complete')
    ap.add_argument('--status', default='partial',
                    choices=['success', 'partial', 'stuck', 'failed'])
    a = ap.parse_args()

    work = a.work
    claims_doc = load(os.path.join(work, 'claims.json'))
    params_doc = load(os.path.join(work, 'params.json'))
    env = load(os.path.join(work, 'env.json'))
    comparison = load(os.path.join(work, 'comparison.json'))
    attribution_doc = load(os.path.join(work, 'attribution.json'))
    inventory = load(os.path.join(work, 'inventory.json'))

    comp, attrib, claims, params = normalise(
        comparison, attribution_doc.get('attributions'), claims_doc.get('claims'),
        params_doc.get('params'))

    runs_dir = os.path.join(work, 'runs')
    runs = sorted(f for f in (os.listdir(runs_dir) if os.path.isdir(runs_dir) else [])
                  if f.endswith('.log'))

    status = a.status
    if status == 'partial' and comp['rows'] and infer_status(comp) == 'success':
        status = 'success'

    payload = {
        'case_id': claims_doc.get('case_id') or (load(a.contract) or {}).get('case_id'),
        'status': status,
        'claims': claims,
        'parameters': params,
        'environment': env or {},
        'missing': inventory.get('missing') or [],
        'runs': runs,
        'comparison': comp,
        'attribution': attrib,
        'verdict': {'reproduced': status == 'success', 'basis': comp.get('summary', {}),
                    'statement': None},
        'evidence': sorted({c.get('anchor') for c in claims if c.get('anchor')}
                           | {p.get('anchor') for p in params if p.get('anchor')}
                           | {'runs/' + r for r in runs}),
        'uncertainty': [a.reason,
                        'emitted by emit_minimal: only what existed in %s was used' % work],
        'change_log': ['fallback emission after: %s' % a.reason],
    }

    contract = load(a.contract)
    raw = contract.get('output_contract') or contract.get('fields') or []
    gaps = []
    if raw:
        out = {'case_id': payload['case_id'], 'status': payload['status']}
        out.update(map_contract(raw, payload, gaps))
    else:
        out = dict(payload)
        gaps.append('no output_contract; canonical schema used')
    for k, v in payload.items():
        out.setdefault(k, v)
    out['case_id'] = payload['case_id']
    out['status'] = payload['status']
    if gaps:
        out['contract_gaps'] = gaps

    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('minimal result: status=%s, %d claims, %d rows -> %s'
          % (status, len(claims), len(comp['rows']), a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
