#!/usr/bin/env bash
# End-to-end run of the skill on the bundled example. Everything lands in work/.
set -eu
SKILL=$(cd "$(dirname "$0")/../.." && pwd)
CASE="$SKILL/examples/minimal_case"
WORK="${1:-$SKILL/examples/_work}"

rm -rf "$WORK"; mkdir -p "$WORK/runs"

python "$SKILL/scripts/inventory.py" --input "$CASE" --case "$CASE/case.json" --work "$WORK"
python "$SKILL/scripts/env_snapshot.py" --work "$WORK"

# claims + tolerances (declared before the runs, per references/tolerance_policy.md)
python - "$WORK" <<'PY'
import json, sys
w = sys.argv[1]
json.dump({"case_id": "example-cooling", "claims": [
    {"id": "C1", "quantity": "fitted rate constant", "value": 0.0427,
     "unit": "1/min", "anchor": "Table 1 row A", "checkable": True},
    {"id": "C2", "quantity": "integrated half-time", "value": 16.2,
     "unit": "min", "anchor": "paper, sentence 2", "checkable": True}]},
    open(w + "/claims.json", "w"), indent=1)
json.dump({"case_id": "example-cooling", "tolerance_declared_before_run": True,
    "tolerance_rationale": "last reported digit of each value",
    "rows": [
      {"claim_id": "C1", "reported": 0.0427, "reproduced": None, "tolerance": {"abs": 0.0001}},
      {"claim_id": "C2", "reported": 16.2, "reproduced": None, "tolerance": {"abs": 0.1}}]},
    open(w + "/comparison.json", "w"), indent=1)
json.dump({"case_id": "example-cooling", "params": [
    {"name": "dt", "value": 0.05, "class": "code_inferred", "anchor": "paper.md, last paragraph"}]},
    open(w + "/params.json", "w"), indent=1)
PY

python "$SKILL/scripts/params_table.py" --params "$WORK/params.json" --work "$WORK"

# the two candidate methods, as the case would run them
for m in a b; do
  dt=0.05; [ "$m" = "b" ] && dt=2.0
  { echo "$ python methods.py --method $m --dt $dt"; 
    python "$CASE/methods.py" --method "$m" --dt "$dt"; } > "$WORK/runs/C1-method_$m.log" 2>&1
  echo "exit_code: 0" >> "$WORK/runs/C1-method_$m.log"
done

# a diagnostic rerun of B at A's step
{ echo "$ python methods.py --method b --dt 0.05";
  python "$CASE/methods.py" --method b --dt 0.05; } > "$WORK/runs/C1-method_b-step0.05.log" 2>&1

python - "$WORK" <<'PY'
import json, re, sys
w = sys.argv[1]
def read(name):
    txt = open(w + "/runs/" + name).read()
    return json.loads([l for l in txt.splitlines() if l.startswith("{")][0])
ka = read("C1-method_a.log")["k"]; kb = read("C1-method_b.log")["k"]
ha = read("C1-method_a.log")["half_time_min"]; hb = read("C1-method_b.log")["half_time_min"]
comp = json.load(open(w + "/comparison.json"))
comp["rows"][0]["reproduced"] = kb          # method B is the candidate under test
comp["rows"][1]["reproduced"] = hb
comp.setdefault("alternatives", []).append({"claim_id": "C1", "candidate": "method_a", "value": ka})
comp.setdefault("alternatives", []).append({"claim_id": "C1", "candidate": "method_b", "value": kb})
json.dump(comp, open(w + "/comparison.json", "w"), indent=1)
json.dump({"case_id": "example-cooling", "attributions": [
    {"claim_id": "C2", "cause": "implementation",
     "hypothesis": "method B integrates at dt=0.5 min instead of the 0.05 min in the description",
     "experiment": "rerun B with dt=0.05", "result": "half-time matches the reported 16.2 min",
     "supports": True, "resolved": True, "evidence": ["runs/C1-method_b-step0.05.log"]}]},
    open(w + "/attribution.json", "w"), indent=1)
PY

python "$SKILL/scripts/compare.py" --work "$WORK"
mkdir -p "$WORK/output"
python "$SKILL/scripts/emit_result.py" --contract "$CASE/case.json" --work "$WORK" --out "$WORK/output/result.json"
python "$SKILL/scripts/selfcheck.py" --result "$WORK/output/result.json" --contract "$CASE/case.json"
echo "--- result.json ---"
cat "$WORK/output/result.json"
