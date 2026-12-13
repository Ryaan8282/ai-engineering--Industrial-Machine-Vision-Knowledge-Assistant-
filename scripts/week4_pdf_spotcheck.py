"""Topic 4 follow-up: check every prepared chunk against its source PDF page.

Needs the two approved PDFs in data/raw/ (kept out of the repository).
For each record in data/pipeline_v1/documents/prepared_text.jsonl the chunk text
(lower-cased, letters and digits only) is searched for on the labelled page:
  exact   = the whole chunk appears on that page
  partial = at least 80% of overlapping 30-character windows appear on that page
  missing = neither
Usage (from the repository root):  python scripts/week4_pdf_spotcheck.py
Writes docs/week4_evidence/week4_pdf_spotcheck.json
"""
import collections
import hashlib
import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "pipeline_v1" / "documents"
OUT = ROOT / "docs" / "week4_evidence" / "week4_pdf_spotcheck.json"


def norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def match(text, page_text):
    t = norm(text)
    if t in page_text:
        return "exact"
    windows = [t[i:i + 30] for i in range(0, max(1, len(t) - 29), 15)]
    return "partial" if sum(w in page_text for w in windows) / len(windows) >= 0.8 else "missing"


def main():
    manifest = json.loads((DATA / "pipeline_manifest.json").read_text(encoding="utf-8"))
    pages, sources = {}, {}
    for src in manifest["sources"]:
        pdf = ROOT / src["path"]
        sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
        sources[src["source_id"]] = {"file": pdf.name, "sha256_matches_manifest": sha == src["sha256"]}
        with pymupdf.open(pdf) as doc:
            for i, page in enumerate(doc, start=1):
                pages[(src["source_id"], i)] = norm(page.get_text())
    recs = [json.loads(l) for l in (DATA / "prepared_text.jsonl").read_text(encoding="utf-8").splitlines() if l]
    results = {r["record_id"]: match(r["text"], pages.get((r["source_id"], r["page"]), "")) for r in recs}
    sample = json.loads((ROOT / "docs" / "week4_evidence" / "week4_quality_checks.json").read_text(encoding="utf-8"))
    sample_ids = [s["record_id"] for s in sample["manual_review_sample"]]
    out = {
        "pymupdf_version": f"PyMuPDF {pymupdf.version[0]} (MuPDF {pymupdf.version[1]})",
        "sources": sources,
        "records_checked": len(recs),
        "result_counts": dict(collections.Counter(results.values())),
        "not_exact": {k: v for k, v in results.items() if v != "exact"},
        "manual_sample_results": {k: results[k] for k in sample_ids},
    }
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "manual_sample_results"}, indent=1))


if __name__ == "__main__":
    main()
