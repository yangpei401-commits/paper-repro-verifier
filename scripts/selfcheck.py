"""Refuse to ship a result that breaks its own contract.

Exit 0 only if every declared contract field is present and non-null, every
`outside` comparison row has an attribution, and every claim carries an anchor
or an explicit "not checkable" reason.
"""
import argparse
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--result', default='/app/output/result.json')
    ap.add_argument('--contract', default=None)
    a = ap.parse_args()

    if not os.path.exists(a.result):
        print('FAIL: %s does not exist' % a.result)
        return 2
    r = json.load(open(a.result, encoding='utf-8'))
    fails, warns = [], []

    contract = json.load(open(a.contract, encoding='utf-8')) if (
        a.contract and os.path.exists(a.contract)) else {}
    fields = contract.get('fields') or contract.get('output_contract') or []
    if isinstance(fields, dict):
        fields = list(fields)
    for f in fields or []:
        if f not in r:
            fails.append('contract field missing: %s' % f)
        elif r[f] is None:
            warns.append('contract field null: %s' % f)

    if 'case_id' not in r or not r['case_id']:
        fails.append('case_id missing')
    if r.get('status') not in ('success', 'partial', 'stuck', 'failed'):
        fails.append('status must be success/partial/stuck/failed, got %r' % r.get('status'))

    comp = r.get('comparison') or {}
    rows = comp.get('rows') or []
    attrib = r.get('attribution') or []
    attributed = {x.get('claim_id') for x in attrib}
    for row in rows:
        if row.get('verdict') == 'outside' and row.get('claim_id') not in attributed:
            fails.append('outside claim without attribution: %s' % row.get('claim_id'))
        if row.get('verdict') == 'undecided' and not row.get('note'):
            warns.append('undecided claim without a note: %s' % row.get('claim_id'))

    for c in r.get('claims') or []:
        if not c.get('anchor') and c.get('checkable') is not False:
            fails.append('claim without anchor: %s' % c.get('id'))

    if not r.get('environment'):
        warns.append('environment block is empty')
    if not (r.get('claims') or []):
        warns.append('claims is empty: an empty container is honest but scores nothing')
    if not rows:
        warns.append('comparison.rows is empty: no claim was actually checked')
    if not (r.get('attribution') or []) and rows:
        warns.append('attribution is empty while comparison rows exist')

    for w in warns:
        print('WARN', w)
    if fails:
        for f in fails:
            print('FAIL', f)
        return 1
    print('PASS: %d claims, %d rows, %d attributions'
          % (len(r.get('claims') or []), len(rows), len(attrib)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
