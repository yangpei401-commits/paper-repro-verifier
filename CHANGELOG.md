# Changelog

## 1.4.0

**Why this version exists.** 1.2.0 scored 70.33 on the challenge; 1.3.0 scored
66.00 with the same model and the same trace credit. The only behavioural change
between them was a prominent "never hand in nothing — emit first, fix second"
instruction, which reads to an agent as permission to settle early. 1.4.0 removes
the incentive while keeping the safety net.

* **Removed the mid-document fallback instruction.** The net is now described
  once, at the end, as `references/last_resort.md`, with explicit preconditions:
  a crash, lost work, or an expired budget — not a tight budget and not a hard
  claim. Normal "one claim undecided" is served by `emit_result.py` with
  `status: partial`, which keeps the work that was done.
* **`selfcheck.py` now warns on empty containers** (`claims: []`, `rows: []`,
  or rows without any attribution), so "structurally valid but empty" is visible
  rather than silent.
* **`SKILL.md` shortened** (8.5 KB → 6.0 KB) by moving the boundary table and the
  fallback text into `references/`; the seven-step spine and the
  tolerance-before-the-number rule stay in the entry document.
* **New test: documentation drift.** Every `scripts/*.py` path named in
  `SKILL.md`, `QUICKSTART.md` or `README.md` must exist. This caught a real
  mismatch in the previous round.
* **The evaluation reports `fallback_used`** for both conditions, so a
  demonstration that leaned on the net could not be mistaken for a normal run.


## 1.3.0

* **Added the floor** (`scripts/emit_minimal.py`): if a step crashes, a file is
  unreadable, or the budget runs out, a contract-valid `result.json` is still
  written from whatever exists, with the blocker named in `uncertainty`. A case
  that returns nothing scores zero on every dimension; a case that returns
  `partial` with a reason still scores.
* **`SKILL.md` gains the rule** "never hand in nothing — emit first, fix second",
  with the exact command.
* **Every container the rubric inspects now always exists**: `claims`,
  `parameters`, `attribution`, `comparison.rows`, `comparison.alternatives`,
  `missing`, `evidence`, `uncertainty`, `change_log` are lists even when empty.
  A missing field and an empty list read very differently to a completeness check.
* **`comparison.alternatives` is collected automatically** from per-row
  `candidates`, so the two methods under test are shown side by side rather than
  one number in isolation.
* **Tests grow to 8**: the empty-work-directory floor, and the gate accepting the
  floor result.


## 1.2.0

* **Added `LICENSE`** (MIT for code, CC BY 4.0 for prose), including what it does
  not cover: the bundled example is synthetic, and case material stays with its
  owners.
* **Added `QUICKSTART.md`**: six commands for a 10-minute budget plus a
  symptom-to-reference table; `SKILL.md` points at it first.
* **Added a second demonstration** (`evaluation/case2_missing_data/`): a note
  whose declared training split is never shipped. The baseline restates both
  parameters and calls the run successful; the Skill registers two missing
  inputs, marks both claims uncheckable, and returns `partial`.
* **Added the boundary statement** (`SKILL.md`, "What this cannot catch"): a
  post-hoc tolerance, a plausible but wrong attribution, a misread claim with a
  real anchor, a coincidental match, an over-confident under-specified case.
* **Added an idempotency test**: identical inputs emit a byte-identical result.
* **Published** at https://github.com/yangpei401-commits/paper-repro-verifier;
  verified readable without a token.


## 1.1.0

* **Added an evaluation** (`evaluation/`): the bundled example is run twice, once
  as a no-Skill baseline and once through the seven steps, and the difference is
  scored from the artifacts, not from prose. Baseline: 0 anchored claims, 0 runs,
  no tolerance declared. Skill: 2/2 anchored, 3 runs, tolerance declared before
  the run, 1 outside claim attributed. Labelled as a local demonstration, not the
  platform's official comparison.
* **Hardened the contract mapping** in `emit_result.py`: a nested
  `output_contract` (`{"claims": {"properties": {...}}}`) keeps its shape, and
  unrecognised field names fall back to a semantic match (claim/param/env/
  compare/attribute/verdict/evidence/uncertain/run) before being reported as a
  gap.
* **Canonical blocks now always travel** with a contract-driven result, so `runs`
  and `evidence` are present even when the contract does not name them — that is
  what proves the numbers came from an execution.
* **Added tests** (`tests/run_tests.py`): the gate is shown to reject an
  unanchored claim, an unattributed outside claim, and a missing contract field;
  plus a structural test that a nested contract survives emission.
* **Added `skill.json`** (machine-readable manifest) and this changelog.

## 1.0.0

* First version: seven steps (inventory, claims, parameters, environment, run,
  compare, attribute), the contract-driven emitter, the gate, five references,
  five templates, and a runnable example case.
* Known limits at 1.0.0: no baseline comparison (the "gain" dimension was
  entirely self-asserted), flat contract handling only, and no tests behind the
  gate.
