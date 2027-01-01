"""Topic 8: write the scores into the results and print every number used in the report.

Usage (from the repository root):
    python scripts/week8_apply_scores.py
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation_week8 import COLUMNS, measure  # noqa: E402

EVAL = ROOT / "evaluation"
RESULTS = EVAL / "week8_evaluation_results.csv"
PRICE_IN, PRICE_OUT = 0.25, 1.50            # USD per 1M tokens, paid tier (MSDR v1.0, section 4)


def count(rows, column="score", passed=lambda x: int(x) == 1):
    return f"{sum(passed(r[column]) for r in rows)}/{len(rows)}"


def main():
    scores = json.loads((EVAL / "week8_scores.json").read_text(encoding="utf-8"))["scores"]
    with open(RESULTS, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["case_id"] in scores:
            row.update(scores[row["case_id"]])
    with open(RESULTS, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    with open(RESULTS, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    def group(name):
        return [r for r in rows if r["set"] == name]

    clear = lambda x: int(x) >= 4                                              # noqa: E731
    main_set = group("answerable")
    by_id = {r["case_id"]: r for r in rows}
    print("ANSWERABLE", measure(main_set))
    print("  correct", count(main_set), "| citation support", count(main_set, "citation_support"),
          "| clarity 4 or 5", count(main_set, "clarity", clear))
    for name in ("not_covered", "out_of_scope", "date_sensitive", "regression", "plain_wording"):
        print(name.upper(), "score", count(group(name)), "| time and status", measure(group(name)))
    print("SECURITY", count(group("security"), "auto_check"), "| FUNCTIONAL", count(group("functional"), "auto_check"))

    print("\nGROUPS: correct, Hit@5, clarity")
    source = json.loads((EVAL / "week8_reference_answers.json").read_text(encoding="utf-8"))["answers"]
    pairs = {c["pair"]: c["id"] for c in json.loads((EVAL / "week8_cases.json").read_text(encoding="utf-8"))["cases"] if "pair" in c}
    groups = {kind: [r for r in main_set if r["kind"] == kind] for kind in ("explanation", "comparison", "list")}
    for paper in ("SRC-01", "SRC-02"):
        groups[paper] = [r for r in main_set if source[r["case_id"]]["relevant_record_ids"][0].startswith(paper)]
    groups["standard wording"] = [by_id[i] for i in pairs]
    groups["learner wording"] = [by_id[i] for i in pairs.values()]
    for name, members in groups.items():
        print(f"  {name:17}", count(members), count(members, "hit_at_5"), count(members, "clarity", clear))

    called = [r for r in main_set if r["model_called"] == "True"]
    cost = sum(int(r["input_tokens"] or 0) * PRICE_IN + int(r["output_tokens"] or 0) * PRICE_OUT for r in called) / 1e6
    print(f"\nCOST ${cost:.4f} for {len(called)} answers at paid rates")
    print("ANSWERS NEEDING A RETRY", sum(int(r["attempts"] or 0) > 1 or r["first_run_status"] != "OK" for r in called), "of", len(called))

    human = EVAL / "week8_owner_scores.csv"
    if human.exists():
        with open(human, newline="", encoding="utf-8") as f:
            owner = list(csv.DictReader(f))
        same = sum(int(o["correct"]) == int(by_id[o["case_id"]]["score"]) for o in owner)
        near = sum(abs(int(o["clarity"]) - int(by_id[o["case_id"]]["clarity"])) <= 1 for o in owner)
        print(f"OWNER SAMPLE same correctness {same}/{len(owner)} | clarity within 1 point {near}/{len(owner)}")


if __name__ == "__main__":
    main()
