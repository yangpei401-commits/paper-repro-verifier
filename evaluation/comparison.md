# Skill vs baseline on the bundled example

A local demonstration, not the platform's official comparison.

| metric | baseline (no Skill) | with Skill |
|---|---|---|
| claims_reported | 2 | 2 |
| claims_with_anchor | 0 | 2 |
| claims_checked_by_a_run | 0 | 2 |
| tolerance_declared_before_run | False | True |
| outside_claims | 0 | 1 |
| outside_claims_attributed | 0 | 1 |
| contract_fields_filled | 6/9 | 8/9 |
| runs_executed | 0 | 3 |
| wall_s | 0.0 | 1.7 |
| verifiable | False | True |
| attribution_complete | True | True |
| fallback_used | False | False |

## Case 2 — the declared input is absent

A second, deliberately different case: the note reports two fitted parameters and says the training split is in the repository, but the case ships only the note.

| metric | baseline (no Skill) | with Skill |
|---|---|---|
| status | success | partial |
| missing_inputs_registered | 0 | 2 |
| claims_marked_uncheckable | 0 | 2 |
| claims_asserted_as_checked | 2 | 0 |
| uncertainty_lines | 0 | 1 |
| fabricated_input | True | False |

The baseline restates both parameters and calls the run successful — it never notices that the file the numbers depend on was never delivered. The Skill registers the absence, marks the dependent claims uncheckable, and returns `partial`. Same case, same model, different answer: one is inspectable, the other is a quotation.


The last row matters: neither condition needed the fallback (`emit_minimal.py`). The net exists for a crashed step, not for a normal run — a demonstration that leaned on it would measure nothing.


The baseline gets the numbers right — they are printed in the note — but reports them without anchors, never runs either candidate, declares no tolerance, and has no attribution to offer because it never discovered the disagreement in the first place.
