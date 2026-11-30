# Setting a tolerance before you run

A tolerance answers: *how much difference would still count as agreement?* It
must be written down before the number is produced. Three defensible sources,
in order of preference:

1. **The paper's own precision.** Reports `0.0427` → the last digit is
   meaningful → tolerance `±0.00005` (or `±0.0001` if the table is rounded from
   a figure). If the paper gives an error bar (`0.043 ± 0.002`), use it.
2. **The method's own noise.** Run the same method twice with different seeds /
   step sizes / thread counts. The spread is the floor; the tolerance is that
   spread, not smaller.
3. **The reported comparison convention.** If the paper compares against an
   experiment with a stated tolerance, reuse it.

If none apply, declare a relative tolerance of 1 % and say why in
`comparison.tolerance_rationale`. A tolerance that is chosen to make the answer
"inside" is not a tolerance; it is a fitted parameter.

## Per-claim, not global

Different claims deserve different tolerances: a rate constant from a fit is
tighter than a number read off a figure. Record each row's tolerance in
`comparison.rows[].tolerance` as `{"abs": x}` or `{"rel": y}`.

## When the deviation is inside but large

If a value is inside tolerance but the deviation is structurally suspicious
(e.g. all ten rows drift by the same 0.9 %), note it in `uncertainty` — a
systematic drift is not noise even when it passes.

## When there is no comparable number

If the run produced nothing comparable (the method crashed, the output format
differs), `verdict` is `undecided` and the reason goes in `note`. Do not set
`outside` without a number.
