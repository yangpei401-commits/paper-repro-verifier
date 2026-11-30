# When things are missing, broken, or out of reach

Every branch below must end in a **delivered file**, not in a paragraph saying it
could not be done.

## The repo / code is absent

Register it in `inventory.missing`, then re-implement the described method from
the paper's equations if the text allows it, and mark the parameters you had to
infer as `assumed`. Say in `uncertainty` that the re-implementation is yours.
If the paper gives no equations, `status: "stuck"` with the absent file named.

## A dataset is behind a request or a login

Do not substitute a similar public dataset silently. Record it in `missing`,
check whether the case ships a small sample (often it does), and if not, mark the
dependent claims `"checkable": false` and explain. A claim marked uncheckable is
a valid answer; a claim checked on the wrong data is not.

## Dependency conflict / nothing installs

Prefer a stdlib re-implementation of the small piece you need over a broken
environment. If you must skip, record in `env.deviations` the exact conflict
(`package X requires Y<2, present Y=2.1`) and continue with what imports.

## Not enough compute for the full run

Run the smallest slice that can still decide a claim: one seed, one condition,
one row. State the reduction (`n=1 of 10 conditions`) in `uncertainty` and in the
run log's command line. Never present a slice as the full reproduction.

## The evaluation script is missing

That is itself a finding: the paper's metric is then `under-specified`. Recompute
the metric from the paper's definition, and record the definition you used with
its anchor. If two definitions are plausible, compute both and report the spread.

## The numbers are close but the wrong way round

Do not flip signs or relabel columns to make it fit. Record the observation
(`reproduced 0.0421 vs reported -0.0427, sign differs`) as an `implementation`
or `reporting` candidate with the test that would decide.

## Time or budget runs out

Write `result.json` with what is finished, `status: "partial"`, and a
`change_log` entry naming the next step. A partial file that loads beats a
complete one that does not exist.
