# Example case (example output, not a formal test result)

`minimal_case/` is a runnable demonstration of the Skill on a case it can
actually decide.

* `paper.md` — a two-claim note: `k = 0.0427 min^-1` (Table 1) and
  `t_1/2 = 16.2 min`, fitted with a time step of 0.05 min.
* `methods.py` — the same log-linear fit under two integration steps: method A
  uses the stated 0.05 min, method B uses 2.0 min.
* `case.json` — the declared `output_contract` (nine fields).
* `run_example.sh` — drives `inventory → env → params → runs → compare → emit →
  selfcheck` and prints the result.
* `expected_result.json` — what the run produces. **Example output**, not a
  formal test result and not an answer to any hidden case.

What it demonstrates: `C1` lands inside its tolerance (deviation 1e-5 against
0.0001), `C2` lands outside (16.0 vs 16.2 against 0.1), and the attribution
names the integration step as the cause, confirmed by the diagnostic rerun at
0.05 min, which returns 16.25 min. Status is `partial` — the honest label for a
mostly-reproduced claim set with one attributed deviation.
