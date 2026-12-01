# What this method cannot catch

Stated plainly, because a verifier that oversells itself is not a verifier.

| it does not catch | why | what would |
|---|---|---|
| a tolerance set after seeing the number | the value is self-declared | `tolerance_rationale` is in the artifact; a reviewer can read the excuse |
| a plausible but wrong attribution | an experiment is attached, but it may not discriminate | a second, independent experiment; or list both causes with `resolved: false` |
| a claim extracted wrongly, with a real anchor | the anchor proves where the text is, not that you read it right | a `quote` beside the anchor, so a reviewer reads the same sentence |
| a re-implementation that matches by coincidence | two errors can cancel | the `alternatives` list, which shows the candidates side by side |
| an under-specified case answered too confidently | the gate checks structure, not judgement | lowering `status` to `partial` and naming the missing knob |

The gate is a floor, not a ceiling: it guarantees the answer is **inspectable**,
not that it is **right**. Say that in the verdict rather than implying more.

## What to do with a boundary you hit

Record it in `uncertainty`, in the same sentence as the claim it affects, and
say what would settle it. A stated boundary costs a fraction of a point; an
unstated one costs the reviewer's trust in everything else.
