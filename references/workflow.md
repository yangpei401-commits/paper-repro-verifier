# The seven steps in detail

All files are UTF-8 JSON. `case_id` is taken from `case.json` (fall back to the
input directory name). Paths inside JSON are **relative to `/app/work`** so the
record survives being moved.

## 1. Inventory (`scripts/inventory.py`)

```bash
python scripts/inventory.py --input /input --work /app/work
```

Produces `work/inventory.json`:

```json
{"case_id": "...", "root": ["/input", "/app/work"],
 "files": [{"path": "input/paper.pdf", "sha256": "...", "bytes": 812345,
            "role": "paper|code|data|config|log|unknown"}],
 "missing": [{"item": "training split", "declared_in": "paper p.4", "status": "absent"}]}
```

`missing` is not an error list. It is a **deliverable**: a reviewer needs to know
what the case does not contain. Write one entry for every material the paper or
the case declares that you could not find.

## 2. Claims

One entry per number you will actually check — not every number in the paper.

```json
{"claims": [{"id": "C1", "quantity": "slope of cooling curve",
             "value": 0.0427, "unit": "1/min", "anchor": "Table 2, row 3",
             "quote": "the fitted rate constant was 0.0427 min-1",
             "checkable": true}]}
```

`anchor` must be specific enough for another person to land on it: page, table,
row, figure panel, or file+line. If the paper gives no unit, record
`"unit": null` and say so; do not silently assume one.

Set `"checkable": false` for claims whose inputs are absent, and explain in
`uncertainty`.

## 3. Parameters (`scripts/params_table.py`)

```bash
python scripts/params_table.py --claims work/claims.json \
    --override key=value --out work/params.json
```

Every entry carries its provenance class:

| class | meaning | rule |
|---|---|---|
| `paper_stated` | the value appears in the material | quote + anchor required |
| `code_inferred` | the value is the default in the code | file:line required |
| `assumed` | you chose it | justification required |

Conflicts are the interesting case: paper says 0.05, code default says 0.02.
Record **both** (`"value"`, `"conflict": {"code": 0.02, "anchor": "run.py:31"}`)
and run the sensitivity both ways if the budget allows. Never average them.

## 4. Environment (`scripts/env_snapshot.py`)

`work/env.json` records interpreter, platform, package versions, seeds, CPU
count, and a `deviations` list against anything the paper states (e.g. "paper
used 8 GPUs; we ran on 4 CPU cores").

## 5. Run

One log per run, named `work/runs/<run_id>.log`, containing:

```
$ <exact command>
exit_code: 0
wall_s: 12.4
<raw stdout/stderr>
```

`run_id` convention: `<claim_id>-<variant>`, e.g. `C1-method_a`, `C1-method_a-step0.01`.
The comparison reads the numbers back out of these logs, so keep them complete.

## 6. Compare (`scripts/compare.py`)

```bash
python scripts/compare.py --claims work/claims.json --comparison work/comparison.json
```

`work/comparison.json`:

```json
{"tolerance_declared_before_run": true,
 "rows": [{"claim_id": "C1", "reported": 0.0427, "reproduced": 0.0421,
           "abs_dev": 0.0006, "rel_dev": 0.014, "tolerance": {"abs": 0.001},
           "verdict": "inside"}]}
```

`verdict` is `inside`, `outside`, or `undecided` (when the run did not produce a
comparable number — say why).

## 7. Attribute

For each `outside` row, one entry per **plausible** cause, not one per claim.
Use `references/attribution_taxonomy.md`. Structure:

```json
{"attributions": [{"claim_id": "C1", "cause": "implementation",
                   "hypothesis": "method B integrates with dt=0.5 vs A's 0.05",
                   "experiment": "rerun B with dt=0.05",
                   "result": "reproduced 0.0426, deviation 0.0001",
                   "supports": true, "evidence": ["runs/C1-method_b-step0.05.log"]}]}
```

If two causes cannot be separated within budget, list both and set
`"resolved": false` with the experiment that would separate them.

## Then

```bash
python scripts/emit_result.py --contract work/contract.json --work work --out /app/output/result.json
python scripts/selfcheck.py --result /app/output/result.json --contract work/contract.json
```

The second command must exit 0. If it does not, fix the result rather than the
checker.
