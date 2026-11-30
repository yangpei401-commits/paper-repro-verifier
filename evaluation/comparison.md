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
| wall_s | 0.0 | 1.5 |
| verifiable | False | True |
| attribution_complete | True | True |

The baseline gets the numbers right — they are printed in the note — but reports them without anchors, never runs either candidate, declares no tolerance, and has no attribution to offer because it never discovered the disagreement in the first place.
