# Quickstart — the first ten minutes

For an agent under a tight budget. Do these six things before reading anything
else; the references are for when a step surprises you.

## 0. Look, then decide (1 min)

```bash
cat /input/case.json            # output_contract, case_id
ls -R /input | head -50         # what material actually arrived
cat /input/task.md | head -80   # what is being asked
```

Write down: the claim(s) to check, the candidate method(s), and whether the
inputs the claim needs are present. If a required input is absent, say so now —
it changes the shape of the answer.

## 1. Inventory (1 min)

```bash
python scripts/inventory.py --input /input --case /input/case.json --work /app/work
```

Open `work/inventory.json`. The `missing` list is a deliverable, not an error.

## 2. Claims + tolerances, before any run (2 min)

Write `work/claims.json` — one entry per number you will check, each with an
`anchor`. Then write `work/comparison.json` with the tolerances already in it:

```json
{"case_id": "...", "tolerance_declared_before_run": true,
 "tolerance_rationale": "last reported digit",
 "rows": [{"claim_id": "C1", "reported": 0.0427, "reproduced": null,
           "tolerance": {"abs": 0.0001}}]}
```

The tolerance goes in **before** the number. If you write it after, say so in
`uncertainty`.

## 3. Parameters + environment (2 min)

```bash
python scripts/params_table.py --work /app/work        # edit work/params.json first
python scripts/env_snapshot.py --work /app/work
```

Every knob gets a class: `paper_stated`, `code_inferred`, `assumed`. A paper/code
conflict is recorded twice, never averaged.

## 4. Run both candidates (3 min)

One log per run under `work/runs/<claim>-<variant>.log`, containing the command,
the exit code, and the raw output. Cheapest run first.

## 5. Compare, attribute, emit (1 min)

```bash
python scripts/compare.py     --work /app/work
#   edit work/attribution.json for every `outside` row
python scripts/emit_result.py --contract /input/case.json --work /app/work \
                              --out /app/output/result.json
python scripts/selfcheck.py   --result /app/output/result.json --contract /input/case.json
```

`selfcheck.py` exiting non-zero is the normal signal that something is missing —
add the anchor or the attribution, do not relax the gate.

## If you are running out of budget

Ship what you have with `status: "partial"` and a `change_log` entry naming the
next step. An inventory + claims + parameters + environment with no runs is
already a defensible answer; a fabricated run is not.

## When to open a reference

| symptom | file |
|---|---|
| a number does not match and you do not know why | `references/attribution_taxonomy.md` |
| you cannot decide the tolerance | `references/tolerance_policy.md` |
| the case has no `case.json`, or an odd contract | `references/result_schema.md` |
| the repo/data/compute is missing | `references/exception_handling.md` |
| you need the exact JSON shape of a step | `references/workflow.md` |
