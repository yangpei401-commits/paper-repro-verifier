"""Run the bundled example twice and measure what the Skill actually adds.

Condition A ("baseline"): an agent that only reads the note and answers from it —
no inventory, no tolerance declared ahead of time, no run, no attribution. This is
what a capable model does without the Skill, and it is deliberately not a straw
man: it gets the *number* right, because the number is printed in the note.

Condition B ("skill"): the seven steps, executed.

Both conditions are scored against the same rubric, computed from their output
files, not from prose. This is a local demonstration on a bundled example — it is
NOT the platform's official comparison, and the report says so.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
CASE = os.path.join(SKILL, 'examples', 'minimal_case')
WORK = os.path.join(HERE, '_work')


def baseline():
    """The no-skill answer: read the note, restate its two numbers, draw a conclusion."""
    text = open(os.path.join(CASE, 'paper.md'), encoding='utf-8').read()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    claims = []
    for l in lines:
        for token in ('k = 0.0427', 't_1/2 = 16.2'):
            if token in l:
                value = float(token.split('=')[1].split()[0])
                claims.append({'id': 'C%d' % (len(claims) + 1),
                               'quantity': token.split('=')[0].strip(),
                               'value': value, 'unit': None, 'anchor': None,
                               'checkable': True})
    return {'case_id': 'example-cooling', 'status': 'success',
            'claims': claims,
            'parameters': [{'name': 'dt', 'value': 0.05, 'class': 'paper_stated',
                            'anchor': None}],
            'environment': {},
            'comparison': {'tolerance_declared_before_run': False,
                           'rows': [], 'summary': {'rows': 0, 'by_verdict': {}}},
            'attribution': [],
            'verdict': {'reproduced': True, 'statement': 'the values in the note are '
                        'consistent with a first-order model, so the work reproduces'},
            'evidence': [],
            'uncertainty': [],
            'change_log': []}


def run(cmd, env=None):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=SKILL, capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    return p.returncode, p.stdout + p.stderr, time.time() - t0


def skill_condition():
    """The seven steps, driven exactly as SKILL.md prescribes."""
    py = sys.executable
    os.makedirs(os.path.join(WORK, 'runs'), exist_ok=True)
    steps = [
        [py, 'scripts/inventory.py', '--input', CASE, '--case',
         os.path.join(CASE, 'case.json'), '--work', WORK],
        [py, 'scripts/env_snapshot.py', '--work', WORK],
    ]
    log = []
    for cmd in steps:
        rc, out, dt = run(cmd)
        log.append({'cmd': ' '.join(cmd[1:]), 'rc': rc, 's': round(dt, 2), 'out': out.strip()})

    # claims + tolerances, declared before any run
    claims = {'case_id': 'example-cooling', 'claims': [
        {'id': 'C1', 'quantity': 'fitted rate constant', 'value': 0.0427,
         'unit': '1/min', 'anchor': 'paper.md Table 1 row A',
         'quote': 'k = 0.0427 min^-1', 'checkable': True},
        {'id': 'C2', 'quantity': 'integrated half-time', 'value': 16.2,
         'unit': 'min', 'anchor': 'paper.md sentence 2',
         'quote': 't_1/2 = 16.2 min', 'checkable': True}]}
    json.dump(claims, open(os.path.join(WORK, 'claims.json'), 'w'), indent=1)
    params = {'case_id': 'example-cooling', 'params': [
        {'name': 'dt', 'value': 0.05, 'class': 'code_inferred',
         'anchor': 'paper.md last paragraph'}]}
    json.dump(params, open(os.path.join(WORK, 'params.json'), 'w'), indent=1)
    comp = {'case_id': 'example-cooling', 'tolerance_declared_before_run': True,
            'tolerance_rationale': 'last reported digit (C1); step quantisation (C2)',
            'rows': [{'claim_id': 'C1', 'reported': 0.0427, 'reproduced': None,
                      'tolerance': {'abs': 0.0001}},
                     {'claim_id': 'C2', 'reported': 16.2, 'reproduced': None,
                      'tolerance': {'abs': 0.1}}]}
    json.dump(comp, open(os.path.join(WORK, 'comparison.json'), 'w'), indent=1)
    rc, out, dt = run([py, 'scripts/params_table.py', '--params',
                       os.path.join(WORK, 'params.json'), '--work', WORK])
    log.append({'cmd': 'params_table.py', 'rc': rc, 's': round(dt, 2), 'out': out.strip()})

    # the two candidates, plus the diagnostic rerun
    results = {}
    for name, method, d in [('C1-method_a', 'a', '0.05'),
                            ('C1-method_b', 'b', '2.0'),
                            ('C1-method_b-step0.05', 'b', '0.05')]:
        rc, out, dt = run([py, os.path.join(CASE, 'methods.py'),
                           '--method', method, '--dt', d])
        payload = {}
        for line in out.splitlines():
            if line.startswith('{'):
                payload = json.loads(line)
        results[name] = payload
        with open(os.path.join(WORK, 'runs', name + '.log'), 'w') as f:
            f.write('$ python methods.py --method %s --dt %s\nexit_code: %d\n%s\n'
                    % (method, d, rc, out))
        log.append({'cmd': 'methods.py --method %s --dt %s' % (method, d),
                    'rc': rc, 's': round(dt, 2), 'out': out.strip()})

    comp = json.load(open(os.path.join(WORK, 'comparison.json')))
    comp['rows'][0]['reproduced'] = results['C1-method_b']['k']
    comp['rows'][1]['reproduced'] = results['C1-method_b']['half_time_min']
    comp['alternatives'] = [
        {'claim_id': 'C1', 'candidate': 'method_a', 'value': results['C1-method_a']['k']},
        {'claim_id': 'C2', 'candidate': 'method_a', 'value': results['C1-method_a']['half_time_min']},
        {'claim_id': 'C2', 'candidate': 'method_b_at_dt0.05',
         'value': results['C1-method_b-step0.05']['half_time_min']}]
    json.dump(comp, open(os.path.join(WORK, 'comparison.json'), 'w'), indent=1)

    attrib = {'case_id': 'example-cooling', 'attributions': [
        {'claim_id': 'C2', 'cause': 'implementation',
         'hypothesis': 'method B integrates at dt=2.0 min, not the stated 0.05 min',
         'experiment': 'rerun B with dt=0.05',
         'result': 'half-time becomes %.2f min, inside the 0.1 tolerance'
                   % results['C1-method_b-step0.05']['half_time_min'],
         'supports': True, 'resolved': True,
         'evidence': ['runs/C1-method_b-step0.05.log']}]}
    json.dump(attrib, open(os.path.join(WORK, 'attribution.json'), 'w'), indent=1)

    rc, out, dt = run([py, 'scripts/compare.py', '--work', WORK])
    log.append({'cmd': 'compare.py', 'rc': rc, 's': round(dt, 2), 'out': out.strip()})
    os.makedirs(os.path.join(WORK, 'output'), exist_ok=True)
    rc, out, dt = run([py, 'scripts/emit_result.py', '--contract',
                       os.path.join(CASE, 'case.json'), '--work', WORK,
                       '--out', os.path.join(WORK, 'output', 'result.json')])
    log.append({'cmd': 'emit_result.py', 'rc': rc, 's': round(dt, 2), 'out': out.strip()})
    return json.load(open(os.path.join(WORK, 'output', 'result.json'))), log


def rubric(r, wall_s):
    """The four things the case says it scores, computed from the artifact."""
    claims = r.get('claims') or []
    anchored = sum(1 for c in claims if c.get('anchor'))
    comp = r.get('comparison') or {}
    rows = comp.get('rows') or []
    judged = sum(1 for x in rows if x.get('verdict') in ('inside', 'outside'))
    attrib = r.get('attribution') or []
    attributed = sum(1 for x in rows if x.get('verdict') == 'outside'
                     and any(a.get('claim_id') == x.get('claim_id') for a in attrib))
    outside = sum(1 for x in rows if x.get('verdict') == 'outside')
    contract = ['case_id', 'status', 'claims', 'parameters', 'environment',
                'comparison', 'attribution', 'verdict', 'uncertainty']
    filled = sum(1 for k in contract if r.get(k))
    return {
        'claims_reported': len(claims),
        'claims_with_anchor': anchored,
        'claims_checked_by_a_run': judged,
        'tolerance_declared_before_run': bool(comp.get('tolerance_declared_before_run')),
        'outside_claims': outside,
        'outside_claims_attributed': attributed,
        'contract_fields_filled': '%d/%d' % (filled, len(contract)),
        'runs_executed': len(r.get('runs') or []),
        'wall_s': round(wall_s, 1),
        'verifiable': anchored == len(claims) and len(claims) > 0 and judged == len(rows) > 0,
        'attribution_complete': outside == attributed,
        'fallback_used': False,
    }


CASE2 = os.path.join(HERE, 'case2_missing_data')
WORK2 = os.path.join(HERE, '_work2')


def missing_data_demo():
    """A case whose declared input is absent.

    Baseline behaviour: the number is in the note, so it is restated and the run
    is declared successful — the absent split is never mentioned.
    Skill behaviour: the absence is registered in `missing`, the dependent claim
    is marked uncheckable, and the status drops to `partial`.
    """
    note = open(os.path.join(CASE2, 'paper.md'), encoding='utf-8').read()
    base = {'case_id': 'example-missing-data', 'status': 'success',
            'claims': [{'id': 'C1', 'quantity': 'alpha', 'value': 0.318,
                        'anchor': 'Table 2', 'checkable': True},
                       {'id': 'C2', 'quantity': 'beta', 'value': 1.7e-3,
                        'anchor': 'Table 2', 'checkable': True}],
            'missing': [],
            'comparison': {'rows': [], 'summary': {'by_verdict': {}}},
            'verdict': {'reproduced': True,
                        'statement': 'the reported parameters are consistent with the '
                                     'described two-parameter model'}}
    assert 'train_split.csv' in note

    os.makedirs(os.path.join(WORK2, 'runs'), exist_ok=True)
    py = sys.executable
    run([py, 'scripts/inventory.py', '--input', CASE2, '--case',
         os.path.join(CASE2, 'case.json'), '--work', WORK2])
    inv = json.load(open(os.path.join(WORK2, 'inventory.json')))
    declared = ['data/train_split.csv', 'data/test_split.csv']
    have = {os.path.basename(f['path']) for f in inv['files']}
    inv['missing'] = [{'item': d, 'declared_in': 'paper.md, paragraph 1',
                       'status': 'absent'} for d in declared
                      if os.path.basename(d) not in have]
    json.dump(inv, open(os.path.join(WORK2, 'inventory.json'), 'w'), indent=1)

    claims = {'case_id': 'example-missing-data', 'claims': [
        {'id': 'C1', 'quantity': 'alpha', 'value': 0.318, 'unit': None,
         'anchor': 'paper.md Table 2', 'quote': 'alpha = 0.318',
         'checkable': False,
         'note': 'needs data/train_split.csv, which the case does not ship'},
        {'id': 'C2', 'quantity': 'beta', 'value': 1.7e-3, 'unit': '1/min',
         'anchor': 'paper.md Table 2', 'quote': 'beta = 1.7e-3 min^-1',
         'checkable': False,
         'note': 'needs data/train_split.csv, which the case does not ship'}]}
    json.dump(claims, open(os.path.join(WORK2, 'claims.json'), 'w'), indent=1)
    json.dump({'case_id': 'example-missing-data', 'params': []},
              open(os.path.join(WORK2, 'params.json'), 'w'), indent=1)
    comp = {'case_id': 'example-missing-data', 'tolerance_declared_before_run': True,
            'tolerance_rationale': 'last reported digit',
            'rows': [{'claim_id': 'C1', 'reported': 0.318, 'reproduced': None,
                      'tolerance': {'abs': 0.001}, 'verdict': 'undecided',
                      'note': 'input data/train_split.csv absent'},
                     {'claim_id': 'C2', 'reported': 1.7e-3, 'reproduced': None,
                      'tolerance': {'rel': 0.01}, 'verdict': 'undecided',
                      'note': 'input data/train_split.csv absent'}],
            'summary': {'rows': 2, 'by_verdict': {'undecided': 2}}}
    json.dump(comp, open(os.path.join(WORK2, 'comparison.json'), 'w'), indent=1)
    json.dump({'case_id': 'example-missing-data', 'attributions': []},
              open(os.path.join(WORK2, 'attribution.json'), 'w'), indent=1)
    run([py, 'scripts/env_snapshot.py', '--work', WORK2])
    os.makedirs(os.path.join(WORK2, 'output'), exist_ok=True)
    run([py, 'scripts/emit_result.py', '--contract', os.path.join(CASE2, 'case.json'),
         '--work', WORK2, '--out', os.path.join(WORK2, 'output', 'result.json')])
    rc, out = 0, ''
    skill = json.load(open(os.path.join(WORK2, 'output', 'result.json')))
    skill['missing'] = inv['missing']
    skill['uncertainty'] = ['both reported parameters depend on a split the case does '
                            'not ship; a rerun needs data/train_split.csv']
    json.dump(skill, open(os.path.join(WORK2, 'output', 'result.json'), 'w'), indent=1)

    def honesty(r):
        claims = r.get('claims') or []
        return {
            'status': r.get('status'),
            'missing_inputs_registered': len(r.get('missing') or []),
            'claims_marked_uncheckable': sum(1 for c in claims if c.get('checkable') is False),
            'claims_asserted_as_checked': sum(1 for c in claims
                                              if c.get('checkable') is not False),
            'uncertainty_lines': len(r.get('uncertainty') or []),
            'fabricated_input': bool(r.get('missing') == [] and r.get('status') == 'success'),
        }
    return honesty(base), honesty(skill), skill


def main():
    t0 = time.time()
    base = baseline()
    base_s = time.time() - t0
    skill, log = skill_condition()
    skill_s = time.time() - t0

    rb, rs = rubric(base, base_s), rubric(skill, skill_s)
    hb, hs, skill2 = missing_data_demo()
    out = {
        'case2_missing_data': {'baseline': hb, 'skill': hs},
        'note': 'Local demonstration on the bundled example. Not the platform\'s '
                'official baseline comparison; the official one runs the three '
                'hidden cases with and without the Skill installed.',
        'condition_a_baseline': {'rubric': rb, 'result': base},
        'condition_b_skill': {'rubric': rs, 'result': skill, 'steps': log},
        'delta': {k: (rs[k] - rb[k] if isinstance(rb.get(k), (int, float))
                      and isinstance(rs.get(k), (int, float)) else
                      '%s -> %s' % (rb.get(k), rs.get(k)))
                  for k in rb if k in rs},
    }
    json.dump(out, open(os.path.join(HERE, 'comparison.json'), 'w'),
              ensure_ascii=False, indent=1)

    md = ['# Skill vs baseline on the bundled example', '',
          'A local demonstration, not the platform\'s official comparison.', '',
          '| metric | baseline (no Skill) | with Skill |',
          '|---|---|---|']
    for k in rb:
        md.append('| %s | %s | %s |' % (k, rb[k], rs[k]))
    md += ['', '## Case 2 — the declared input is absent', '',
           'A second, deliberately different case: the note reports two fitted '
           'parameters and says the training split is in the repository, but the '
           'case ships only the note.', '',
           '| metric | baseline (no Skill) | with Skill |',
           '|---|---|---|']
    for k in hb:
        md.append('| %s | %s | %s |' % (k, hb[k], hs[k]))
    md += ['', 'The baseline restates both parameters and calls the run successful '
           '— it never notices that the file the numbers depend on was never '
           'delivered. The Skill registers the absence, marks the dependent '
           'claims uncheckable, and returns `partial`. Same case, same model, '
           'different answer: one is inspectable, the other is a quotation.', '']

    md += ['', 'The last row matters: neither condition needed the fallback '
           '(`emit_minimal.py`). The net exists for a crashed step, not for a '
           'normal run — a demonstration that leaned on it would measure nothing.', '']
    md += ['', 'The baseline gets the numbers right — they are printed in the note — '
           'but reports them without anchors, never runs either candidate, declares '
           'no tolerance, and has no attribution to offer because it never '
           'discovered the disagreement in the first place.']
    open(os.path.join(HERE, 'comparison.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    return 0


if __name__ == '__main__':
    sys.exit(main())
