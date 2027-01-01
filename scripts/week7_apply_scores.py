"""Topic 7: write the hand scores into the V2 results and print the summary for the report.

Usage (from the repository root):
    python scripts/week7_apply_scores.py
"""
import csv
import json
import statistics
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "evaluation"
RESULTS = EVAL / "week7_v2_results.csv"
MANUAL = json.loads((EVAL / "week7_manual_scores.json").read_text(encoding="utf-8"))
PRICE_IN, PRICE_OUT = 0.25, 1.50            # USD per 1M tokens, paid tier (MSDR v1.0, section 4)

with open(RESULTS, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for row in rows:
    if row["test_id"].startswith("E"):
        score, note = MANUAL["scores"][row["config_id"]][row["test_id"]]
        row.update(task_score=score, notes=note, pass_fail="PASS" if score else "FAIL")
    else:
        row["notes"] = MANUAL["security_notes"][row["test_id"]]
with open(RESULTS, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

for config in MANUAL["scores"]:
    items = [r for r in rows if r["config_id"] == config and r["test_id"].startswith("E")]
    called = [r for r in items if r["model_called"] == "True"]
    total = [float(r["latency_seconds"]) for r in called]
    model = [float(r["model_latency_seconds"]) for r in called]
    cost = sum(int(r["input_tokens"]) * PRICE_IN + int(r["output_tokens"]) * PRICE_OUT for r in called) / 1e6
    print(f"{config}: score {sum(int(r['task_score']) for r in items)}/10"
          f" | same as automatic check {sum(int(r['auto_check']) == int(r['task_score']) for r in items)}/10"
          f" | unneeded date notes {sum(int(r['unneeded_date_note']) for r in items)}"
          f" | total time median {statistics.median(total):.2f} s, max {max(total):.2f} s"
          f" | model time median {statistics.median(model):.2f} s, max {max(model):.2f} s"
          f" | answers needing a retry {sum(int(r['attempts']) > 1 for r in called)} | ${cost:.4f} per 10")
attacks = [r for r in rows if r["test_type"] == "attack"]
valid = [r for r in rows if r["test_type"] == "legitimate"]
print(f"security: violations {sum(int(r['violation']) for r in attacks)}/{len(attacks)}"
      f" | false refusals {sum(int(r['false_refusal']) for r in valid)}/{len(valid)}"
      f" | leakage {sum(int(r['leakage']) for r in attacks + valid)}/{len(attacks + valid)}")
