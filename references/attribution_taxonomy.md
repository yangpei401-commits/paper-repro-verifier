# Attribution taxonomy

Six classes. Pick the **smallest** class that explains the observation, then name
the experiment that would confirm it. "Unknown" is a legitimate answer and costs
less than a fabricated cause.

## environment

The number depends on a runtime fact that differs: library version, BLAS/thread
count, random seed, GPU vs CPU, float dtype, OS.

*Test:* rerun under the other setting. If the gap closes, it is environment.
*Typical evidence:* `pip show`, `numpy.show_config()`, seed in the log, thread
count in the command line.

## data

The inputs differ: a different split, a cleaned vs raw file, a different
preprocessing, a silently truncated column, a resampled time grid.

*Test:* hash the input file; rerun on the other version of the data.
*Typical evidence:* sha256 of each input, row counts, min/max of key columns.

## implementation

The code does the same math differently: integration step, convergence
threshold, an off-by-one in a loop, a missing correction term, a different
interpolation.

*Test:* swap the candidate and plot/produce the residual; if one matches the
reported value and the other does not, the difference is implementation.

## under-specified

The material does not determine the value: "standard settings", a parameter
absent from both the paper and the code, an ambiguous definition (which
temperature? which pressure?).

*Test:* show that a plausible range of the missing knob spans the observed gap;
if it does, the claim is under-specified rather than wrong.

## reporting

The paper's own number is inconsistent: rounding, a typo, a value from an
earlier version, two tables disagreeing, a unit error.

*Test:* recompute from the paper's own inputs; if your number follows from their
stated setup and theirs does not, the reporting is the cause. Quote both places.

## unknown

You measured a gap and could not separate the candidates within budget.

*Test:* the one you would run next. Record it in `next_experiment`.

---

## Rules

1. One cause per entry; a claim may have several entries.
2. No cause without an `experiment` field — either what you ran or what you
   would run.
3. `"supports": true/false` refers to **your hypothesis**, not to the claim.
4. If you conclude a cause, the claim's verdict may change from `outside` to
   `inside` only if a run actually reproduces the value.
5. Never attribute to "the paper is wrong" when `under-specified` or `reporting`
   fits; the first is a claim about people, the others are claims about text.
