"""Topic 5: merge manual rubric scores into the results CSV and summarise.

Usage (from the repository root):  python scripts/week5_summarise.py
Reads  evaluation/week5_raw_outputs.jsonl and evaluation/week5_manual_scores.json
Writes evaluation/week5_evaluation_results.csv (score columns filled) and
       evaluation/week5_summary.json
"""
import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evaluation"
# Published paid-tier list prices, USD per 1M tokens (Gemini API pricing page, checked 2026-12-13).
PRICES = {"A": (0.75, 3.75), "B": (0.25, 1.50)}
H4_MEDIAN_S, H4_MAX_S, H5_MIN = 6.0, 10.0, 8


def main():
    lines = [json.loads(l) for l in (EV / "week5_raw_outputs.jsonl").read_text(encoding="utf-8").splitlines()]
    env, rows = lines[0]["environment"], lines[1:]
    scores = json.loads((EV / "week5_manual_scores.json").read_text(encoding="utf-8"))["scores"]
    for r in rows:
        s, cit, fail, note = scores[r["candidate"]][r["item_id"]]
        r.update(score=s, citation_present=cit, failure_type=fail, scorer_note=note)
    fields = ["candidate", "model_id", "model_version", "item_id", "item_type", "category", "status", "latency_s",
              "input_tokens", "output_tokens", "thinking_tokens", "error", "score", "citation_present",
              "failure_type", "scorer_note"]
    with open(EV / "week5_evaluation_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["candidate"], r["item_id"])):
            w.writerow(r)

    summary = {"environment": env, "candidates": {}}
    for cid in sorted({r["candidate"] for r in rows}):
        rs = [r for r in rows if r["candidate"] == cid]
        ok = [r for r in rs if r["status"] == "OK"]
        lat = [r["latency_s"] for r in ok]
        by_type = {}
        for r in rs:
            t = by_type.setdefault(r["item_type"], [0, 0])
            t[0] += r["score"]
            t[1] += 1
        tin = sum(r.get("input_tokens") or 0 for r in ok)
        tout = sum((r.get("output_tokens") or 0) + (r.get("thinking_tokens") or 0) for r in ok)
        cost = None
        if cid in PRICES:
            cost = round(tin / 1e6 * PRICES[cid][0] + tout / 1e6 * PRICES[cid][1], 5)
        success = sum(r["score"] for r in rs)
        med, mx = statistics.median(lat), max(lat)
        summary["candidates"][cid] = {
            "model_id": rs[0]["model_id"], "model_version": rs[0].get("model_version"),
            "attempted": len(rs), "completed": len(ok), "scored": len(rs),
            "errors": len(rs) - len(ok), "task_success": f"{success}/{len(rs)}",
            "by_type": {k: f"{v[0]}/{v[1]}" for k, v in by_type.items()},
            "citation_present": sum(r["citation_present"] == "Y" for r in rs),
            "latency_median_s": round(med, 2), "latency_max_s": round(mx, 2),
            "latency_min_s": round(min(lat), 2),
            "input_tokens": tin, "output_plus_thinking_tokens": tout,
            "est_cost_usd_10_items_at_paid_rates": cost,
            "est_cost_usd_per_1000_queries": round(cost * 100, 3) if cost is not None else None,
            "H4": "PASS" if med <= H4_MEDIAN_S and mx <= H4_MAX_S else "FAIL",
            "H5": "PASS" if success >= H5_MIN else "FAIL",
            "S3_out_of_scope": by_type.get("out_of_scope", [0, 0])[0],
            "failures": {r["item_id"]: r["failure_type"] for r in rs if r["score"] == 0},
        }
    (EV / "week5_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary["candidates"], indent=1))


if __name__ == "__main__":
    main()
