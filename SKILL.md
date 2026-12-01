---
name: paper-repro-verifier
description: Verify a paper's reported numbers by actually running its method, and turn any mismatch into a verifiable attribution instead of a guess. Use when a task gives you a paper (or a claim sheet) plus candidate code/data and asks whether the reported value can be reproduced, which parameters the claim depends on, or why two candidate implementations disagree. Produces a parameter table with provenance, an environment snapshot, a tolerance-declared comparison, an attribution table, and a verdict.
---

# Paper reproduction & method verification

You are the verifier, not the author. The output that matters is **a claim, a
number, a tolerance, and an attribution** — each pointing at a file, a page, or a
log line that another person can re-open.

> **Budget under ~20 minutes?** Start with `QUICKSTART.md` (six commands), then
> come back here.

## When this applies

A paper plus two candidate methods that disagree; a reported metric that must be
reproduced under a stated environment; a gap that must be attributed rather than
explained away. All three are the same job: **make the claim executable, then
measure the gap.**

## Contract first (before anything else)

1. Read the case's input (`/input/case.json`, `task.md`). Find `output_contract`,
   `case_id`, required fields, and any budget limit.
2. Copy every required field name into `work/contract.json`. Never invent a
   field; never drop one. If there is no contract, use the canonical schema in
   `references/result_schema.md` and say so.
3. Declare tolerances **before** running anything (`references/tolerance_policy.md`).
   A tolerance chosen after seeing the number is not a tolerance.

## The seven steps

Work in `/app/work`; each step writes one JSON file.

| step | script | output | must contain |
|---|---|---|---|
| 1 inventory | `scripts/inventory.py` | `work/inventory.json` | every file read (sha256, role) + a `missing` list |
| 2 claims | you | `work/claims.json` | each number with `anchor` (page/table/line) and the quote |
| 3 parameters | `scripts/params_table.py` | `work/params.json` | every knob tagged `paper_stated` / `code_inferred` / `assumed` |
| 4 environment | `scripts/env_snapshot.py` | `work/env.json` | versions, seeds, and deviations from the paper |
| 5 run | you | `work/runs/*.log` | command, exit code, wall time, raw output |
| 6 compare | `scripts/compare.py` | `work/comparison.json` | per claim: reported, reproduced, deviation, tolerance, verdict |
| 7 attribute | you | `work/attribution.json` | per `outside` claim: cause, the experiment, the evidence |

Then `scripts/emit_result.py` writes `result.json` in the contract's field names,
and `scripts/selfcheck.py` refuses a result with a missing contract field, an
unanchored claim, or an `outside` claim with no attribution.

## Attribution earns the score

An unexplained difference is worth less than an honest "cannot distinguish". Use
the six classes in `references/attribution_taxonomy.md` — `environment`, `data`,
`implementation`, `under-specified`, `reporting`, `unknown` — and for each
candidate cause name **the experiment that would separate it**. If you ran it,
say what it showed; if the budget did not allow it, put that in `uncertainty`
instead of asserting a cause.

## Rules that keep the result legitimate

* Run the code. A number copied from the paper is a claim, never a result.
* If a file, repo, dataset, or licence is absent, register it in
  `inventory.missing` and continue with what exists; never fabricate it.
* If the contract asks for something the materials cannot produce, return
  `status: "partial"` with the blocking file named — not a padded answer.
* Distinguish "we reproduced it" from "we reproduced it by accident": if two
  errors cancel, say which two.
* Every number carries an `anchor` or a log path.
* An empty container (`claims: []`, `rows: []`) is honest but scores nothing.
  Fill it; only leave it empty when the material genuinely does not support it.

## Execution budget

Assume tens of model calls, ~15 minutes, no network at run time. Order the work so
a partial deliverable exists after step 4. Add runs one at a time, cheapest
first, and stop when the claims are decided.

## Files

* `QUICKSTART.md` — the six-command runbook.
* `references/workflow.md` — the seven steps with the exact JSON shapes.
* `references/attribution_taxonomy.md` — six causes, each with its test.
* `references/tolerance_policy.md` — how to set a tolerance before running.
* `references/result_schema.md` — `result.json` and the per-step files.
* `references/exception_handling.md` — missing repo, no access, dependency clash.
* `references/boundary.md` — what this method cannot catch.
* `references/last_resort.md` — `scripts/emit_minimal.py`, and when it is allowed.
* `scripts/`, `templates/`, `examples/minimal_case/`, `evaluation/`, `tests/`.

## Before you answer

Run `python tests/run_tests.py` once if you changed a script. `selfcheck.py`
exiting non-zero is the normal signal to add the missing anchor or attribution,
not to relax the gate.
