# Last resort: `emit_minimal.py`

**This is not a strategy. It is a net.**

Use it only when a run has *failed*, not when it is inconvenient:

* a script raised and you cannot fix it inside the budget, **and** steps 1–6 were
  already attempted for that case;
* the work directory was wiped or is unreadable, **and** you can still describe
  what was attempted;
* the budget expired mid-run, **and** the steps that did complete are on disk.

"A tight budget", "the case looks hard", or "one claim is undecided" are **not**
grounds. In all three of those the right answer is a normal `emit_result.py` with
`status: "partial"` and the undecided claim named — that keeps the work you did.

## The command

```bash
python scripts/emit_minimal.py --contract /input/case.json --work /app/work \
    --out /app/output/result.json --reason "compare.py failed: no rows parsed"
```

It writes a contract-valid `result.json` from whatever JSON exists, names the
blocker in `uncertainty`, and sets `status: "partial"`. It never fabricates a
number and never marks an unrun claim as checked.

## What it costs you

Everything that was still to be done. A case delivered this way loses the
completeness and correctness points for any claim it could not check; it keeps
only the structural credit for having returned a well-formed answer. A case
delivered normally with one undecided claim keeps far more.

So: run it, then keep working if any budget remains — the file can be overwritten
by a later, fuller `emit_result.py`.
