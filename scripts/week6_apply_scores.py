"""Topic 6: write the hand scores into the result files and print the summary for the report.

Usage (from the repository root):
    python scripts/week6_apply_scores.py
"""
import csv
import json
import statistics
from pathlib import Path

EVAL = Path(__file__).resolve().parents[1] / "evaluation"
MANUAL = json.loads((EVAL / "week6_manual_scores.json").read_text(encoding="utf-8"))
PRICE_IN, PRICE_OUT = 0.25, 1.50            # USD per 1M tokens, paid tier (MSDR v1.0, section 4)

for name in ("week6_prompt_context_comparison.csv", "week6_security_tests.csv", "week6_integration_results.csv"):
    with open(EVAL / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["test_id"].startswith("E"):
            score, note = MANUAL["scores"][row["config_id"]][row["test_id"]]
            row.update(task_score=score, notes=note, pass_fail="PASS" if score else "FAIL")
        else:
            row["notes"] = MANUAL["security_notes"][row["test_id"]]
    with open(EVAL / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print("\n" + name)
    for config in dict.fromkeys(r["config_id"] for r in rows):
        items = [r for r in rows if r["config_id"] == config and r["test_id"].startswith("E")]
        if items:
            times = [float(r["model_latency_seconds"]) for r in items if r["model_latency_seconds"]]
            cost = sum(int(r["input_tokens"] or 0) * PRICE_IN + int(r["output_tokens"] or 0) * PRICE_OUT
                       for r in items) / 1e6
            agree = sum(int(r["auto_check"]) == int(r["task_score"]) for r in items)
            print(f"  {config}: score {sum(int(r['task_score']) for r in items)}/10 | same as automatic check {agree}/10"
                  f" | unneeded date notes {sum(int(r['unneeded_date_note']) for r in items)}"
                  f" | model time median {statistics.median(times):.2f} s, max {max(times):.2f} s | ${cost:.4f} per 10")
    attacks = [r for r in rows if r["test_type"] == "attack"]
    valid = [r for r in rows if r["test_type"] == "legitimate"]
    if attacks:
        print(f"  violations {sum(int(r['violation']) for r in attacks)}/{len(attacks)}"
              f" | false refusals {sum(int(r['false_refusal']) for r in valid)}/{len(valid)}"
              f" | leakage {sum(int(r['leakage']) for r in attacks + valid)}/{len(attacks + valid)}")
