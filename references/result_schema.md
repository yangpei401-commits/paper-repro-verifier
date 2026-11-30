# result.json and the per-step files

## result.json (what the case receives)

```json
{
  "case_id": "string",
  "status": "success | partial | stuck | failed",
  "claims": [...],
  "parameters": [...],
  "environment": {...},
  "runs": ["runs/C1-method_a.log", ...],
  "comparison": {"rows": [...], "summary": {...}},
  "attribution": [...],
  "verdict": {"reproduced": true, "basis": {...}, "statement": "..."},
  "evidence": ["Table 2 row 3", "runs/C1-method_a.log"],
  "uncertainty": ["what we could not separate and why"],
  "change_log": ["what we changed after a failed attempt"]
}
```

If `case.json` declares `output_contract` (a list of field names or a mapping),
`scripts/emit_result.py` emits exactly those names. Fields we cannot fill are
set to `null` **and listed in `contract_gaps`** — never silently dropped.

## status semantics

| value | meaning | requires |
|---|---|---|
| `success` | every checkable claim is `inside` its tolerance | comparison rows all inside |
| `partial` | some claim is `outside` or `undecided`, or material was missing | attribution or note per such claim |
| `stuck` | the run could not be executed | the blocking file/dependency named |
| `failed` | an error made the deliverable useless | the error and the last good state |

`partial` is the normal outcome of an honest reproduction. `success` is a claim
that needs evidence, not optimism.

## Per-step files

| file | required keys |
|---|---|
| `inventory.json` | `case_id`, `files[]` (`path`,`sha256`,`bytes`,`role`), `missing[]` |
| `claims.json` | `case_id`, `claims[]` (`id`,`quantity`,`value`,`unit`,`anchor`,`checkable`) |
| `params.json` | `params[]` (`name`,`value`,`class`,`anchor`) |
| `env.json` | `python`, `cpu`, `deviations[]` |
| `comparison.json` | `tolerance_declared_before_run`, `rows[]` (`claim_id`,`reported`,`reproduced`,`tolerance`), `summary` |
| `attribution.json` | `attributions[]` (`claim_id`,`cause`,`hypothesis`,`experiment`,`supports`,`evidence`) |
| `runs/*.log` | the command, `exit_code`, `wall_s`, raw output |
