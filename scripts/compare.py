"""Compare reproduced values against the reported ones under a pre-declared tolerance.

Input:  work/comparison.json with rows carrying {claim_id, reported, reproduced,
        tolerance: {abs|rel}} — the tolerance must already be there.
Output: the same file with abs_dev / rel_dev / verdict filled in, plus a summary.
Exit code 0 always; the verdict is data, not an error.
"""
import argparse
import json
import os
import sys


def verdict(reported, reproduced, tol):
    if reproduced is None or reported is None:
        return 'undecided', None, None
    abs_dev = abs(reproduced - reported)
    rel_dev = abs_dev / abs(reported) if reported else None
    if not tol:
        return 'undecided', abs_dev, rel_dev
    if 'abs' in tol:
        inside = abs_dev <= float(tol['abs'])
    elif 'rel' in tol:
        inside = (rel_dev is not None and rel_dev <= float(tol['rel']))
    else:
        inside = False
    return ('inside' if inside else 'outside'), abs_dev, rel_dev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--comparison', default=None)
    ap.add_argument('--claims', default=None)
    ap.add_argument('--work', default='/app/work')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()

    path = a.comparison or os.path.join(a.work, 'comparison.json')
    if not os.path.exists(path):
        raise SystemExit('missing %s: write it with the tolerances first' % path)
    doc = json.load(open(path, encoding='utf-8'))
    if not doc.get('tolerance_declared_before_run'):
        doc.setdefault('warnings', []).append(
            'tolerance_declared_before_run is false: say in uncertainty how the tolerance was set')

    rows = doc.get('rows') or []
    for r in rows:
        v, ad, rd = verdict(r.get('reported'), r.get('reproduced'), r.get('tolerance'))
        r['verdict'] = v
        r['abs_dev'] = ad
        r['rel_dev'] = rd

    counts = {}
    for r in rows:
        counts[r['verdict']] = counts.get(r['verdict'], 0) + 1
    doc['summary'] = {'rows': len(rows), 'by_verdict': counts,
                      'all_inside': counts.get('outside', 0) == 0 and counts.get('undecided', 0) == 0}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print('comparison: %s -> %s' % (counts, path))
    for r in rows:
        print('  %-6s %-10s reported=%s reproduced=%s dev=%s' %
              (r.get('claim_id'), r['verdict'], r.get('reported'),
               r.get('reproduced'), r.get('abs_dev')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
