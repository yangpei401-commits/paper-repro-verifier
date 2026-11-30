# Changelog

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
