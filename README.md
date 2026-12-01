# paper-repro-verifier

A Skill for the "paper reproduction and method verification" case type: given a
paper (or a claim sheet) plus candidate code/data, it produces a *checkable*
answer — claims with anchors, a parameter table with provenance, an environment
snapshot, a tolerance-declared comparison, an attribution table, and a verdict —
rather than a narrative that merely restates the paper.

## What it is for

Three case shapes are covered by the same seven steps:

1. two candidate numerical methods disagree; which one is faithful to the text?
2. a reported metric must be reproduced under a stated environment;
3. a gap must be attributed rather than explained away.

The Skill is deliberately **contract-driven**: it reads `case.json`'s
`output_contract` and emits exactly those field names, listing anything it cannot
fill in `contract_gaps` instead of dropping it.

## Install / call

The evaluator installs the directory under `/skills/weekly-skill`. At run time:

```bash
python scripts/inventory.py   --input /input --case /input/case.json --work /app/work
python scripts/env_snapshot.py --work /app/work
#   ... claims + tolerances, runs ...
python scripts/params_table.py --work /app/work [--override key=value]
python scripts/compare.py      --work /app/work
python scripts/emit_result.py  --contract /input/case.json --work /app/work \
                               --out /app/output/result.json
python scripts/selfcheck.py    --result /app/output/result.json --contract /input/case.json
```

`selfcheck.py` must exit 0. It refuses a result whose `outside` claim has no
attribution, whose claim has no anchor, or whose contract field is missing.

## Layout

```
SKILL.md                      what to do, in order
QUICKSTART.md                 the six-command runbook for a 10-minute budget
references/workflow.md        the seven steps with the JSON shapes
references/attribution_taxonomy.md   six cause classes, each with a test
references/tolerance_policy.md       how to declare a tolerance before running
references/result_schema.md          result.json and the per-step files
references/exception_handling.md     missing repo/data/compute, conflicts
references/boundary.md               what the method cannot catch
references/last_resort.md            emit_minimal.py, and when it is allowed
scripts/inventory.py          hash + classify inputs, register what is absent
scripts/env_snapshot.py       interpreter, packages, seeds, deviations from paper
scripts/params_table.py       provenance-tagged parameter table, conflicts kept
scripts/compare.py            deviations vs pre-declared tolerances
scripts/emit_result.py        result.json in the contract's field names
scripts/selfcheck.py          the gate: no unattributed outside claim ships
scripts/emit_minimal.py       last resort: a valid result from whatever exists
templates/                    blank JSON/Markdown skeletons
examples/minimal_case/        a runnable two-method disagreement, end to end
evaluation/                   two demonstrations, each scored from the artifacts:
                              two-method disagreement, and a case whose declared
                              input is absent
tests/run_tests.py            6 checks: the gate rejects three bad results, a
                              nested contract survives, emission is idempotent
skill.json                    machine-readable manifest
CHANGELOG.md                  what changed and which known limit it closed
LICENSE                       MIT (code) / CC BY 4.0 (text)
```

## Verification

```bash
python tests/run_tests.py              # 5 checks: gate rejects unanchored /
                                       # unattributed / incomplete results, and a
                                       # nested contract survives emission
python evaluation/run_comparison.py    # baseline vs Skill on the example
```

`evaluation/` is a **local demonstration**, not the platform's official
comparison: it shows that the Skill changes the kind of output (anchored,
executed, tolerance-declared, attributed) and that the change is measurable from
the artifacts alone. The platform runs its own comparison on the three hidden
cases.

## Using it on your own case

1. Put the case's inputs where the case says (`/input`), and its `case.json` if
   it has one; the Skill reads `output_contract` when present.
2. Run the steps in order, writing the intermediate JSON into `/app/work`.
3. Before the first run, write `comparison.json` with the tolerances already in
   it — the tolerance is part of the question, not of the answer.
4. Finish with `emit_result.py` then `selfcheck.py`; a non-zero exit from the
   gate means the answer is not yet checkable, not that the gate is wrong.

## Licence

Code MIT, prose CC-BY-4.0. The bundled example is synthetic and contains no
third-party material.

## Dependencies

Python 3.9+ standard library only. `numpy`/`scipy` are used if the case's own
code needs them; the Skill's own scripts do not import them.

## Limits (stated, not hidden)

* The Skill does not read PDFs itself; it consumes text the case provides (or
  the platform's PDF text tool when present).
* It cannot verify a claim whose inputs are absent — it marks the claim
  `checkable: false` and says what would settle it.
* It does not run the case's code for you; it structures the run, records it, and
  compares. The method choice stays with the analyst.
* Attribution is a hypothesis with an experiment attached, not a verdict on the
  authors.

## Example

`examples/minimal_case/` is a self-contained case: a note claims `k = 0.0427`
and `t_1/2 = 16.2 min`; two implementations differ only in the integration step;
`run_example.sh` drives the whole Skill and ends with a `result.json` that marks
`C1` inside and `C2` outside, with the attribution to `implementation` confirmed
by a diagnostic rerun. The expected output is stored beside it, labelled as an
example, not as a formal test result.
