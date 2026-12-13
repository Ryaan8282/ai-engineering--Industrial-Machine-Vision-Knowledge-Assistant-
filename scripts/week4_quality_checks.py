"""Topic 4 — small additional data-quality checks on the Topic 3 Part C output.

Audits data/pipeline_v1/documents/prepared_text.jsonl against its matching
data/pipeline_v1/documents/pipeline_manifest.json. Standard library only; no
embeddings, retrieval or model calls (Topic 4 boundary).

Usage (from the repository root):
    python scripts/week4_quality_checks.py
Writes docs/week4_evidence/week4_quality_checks.json and prints a summary.
"""
import collections
import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "pipeline_v1" / "documents"
OUTPUT = DATA_DIR / "prepared_text.jsonl"
MANIFEST = DATA_DIR / "pipeline_manifest.json"
EVIDENCE = ROOT / "docs" / "week4_evidence" / "week4_quality_checks.json"

REQUIRED_FIELDS = ["record_id", "source_id", "source", "source_title", "source_url",
                   "source_sha256", "publication", "publication_date", "access_rights",
                   "page", "processing", "text"]
RECORD_ID = re.compile(r"^SRC-0[12]-\d{5}$")
MAX_CHARS = 500
SAMPLE_SEED = 4
SAMPLE_PER_SOURCE = 10
AUDIT_DATE = "2026-12-13"

# Bibliography / back-matter heuristic: citation-like patterns in one chunk.
CITE_PATTERNS = [
    re.compile(r"\(\d{4}[a-z]?\)\.?"),          # APA year: (2019).
    re.compile(r"\b(19|20)\d{2}, \d+, "),        # MDPI: 2021, 13, 12051
    re.compile(r"\[CrossRef\]|\[PubMed\]|\[Google Scholar\]"),
    re.compile(r"(^|\s)\d{1,3}\.\s+[A-Z][a-zA-Z\-']+,\s+[A-Z]\."),  # "126. Wang, X."
    re.compile(r"\b\d+\(\d+(–\d+)?\),\s*\d+"),  # volume(issue), pages
    re.compile(r"https?://doi\.org/"),
]
TOPICS = {
    "illumination_lighting": r"\billuminat\w*|\blighting\b|\blight source",
    "image_acquisition_camera": r"\bcamera\w*|\bimage acquisition|\bsensor\w*|\blens\w*",
    "classical_image_processing": r"\bsegmentation\b|\bedge detection|\bfilter\w*|\bthreshold\w*|\bmorpholog\w*",
    "deep_learning": r"\bdeep learning\b|\bconvolutional\b|\bCNN\w*|\bneural network\w*|\btransformer\w*",
    "pcb_aoi_axi": r"\bPCB\w*|\bprinted circuit|\bAOI\b|\bAXI\b|\bX-ray\b|\bsolder\w*",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def citation_hits(text):
    return sum(len(p.findall(text)) for p in CITE_PATTERNS)


def alpha_ratio(text):
    chars = [c for c in text if not c.isspace()]
    return sum(c.isalpha() for c in chars) / len(chars) if chars else 0.0


def classify(rec):
    t = rec["text"]
    if citation_hits(t) >= 2:
        return "bibliography_or_backmatter"
    if alpha_ratio(t) < 0.5:
        return "figure_table_or_numeric_residue"
    return "content"


def norm(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def shingles(text, k=5):
    w = norm(text).split()
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    recs = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    src_meta = {s["source_id"]: s for s in manifest["sources"]}
    pages = {sid: v["pages"] for sid, v in manifest["inspection"].items()}
    out = {"audit_date": AUDIT_DATE, "audited_output": str(OUTPUT.relative_to(ROOT)),
           "manifest": str(MANIFEST.relative_to(ROOT)), "population": len(recs),
           "inspection_unit": "one JSONL chunk record"}

    # Integrity against manifest
    out["output_checksums_match_manifest"] = {
        p: sha256(ROOT / p) == h for p, h in manifest["validation"]["output_sha256"].items()}
    out["record_count_matches_manifest"] = len(recs) == manifest["validation"]["record_count"]
    out["records_per_source"] = dict(collections.Counter(r["source_id"] for r in recs))

    # V1 — provenance completeness (FR3 / RAI2)
    v1_fail = []
    ids = collections.Counter(r.get("record_id") for r in recs)
    for r in recs:
        problems = [f for f in REQUIRED_FIELDS if r.get(f) in (None, "")]
        sid = r.get("source_id")
        if not RECORD_ID.match(str(r.get("record_id", ""))) or ids[r.get("record_id")] > 1:
            problems.append("record_id")
        if sid not in src_meta:
            problems.append("source_id")
        else:
            if r.get("source_sha256") != src_meta[sid]["sha256"]:
                problems.append("source_sha256")
            if r.get("source_url") != src_meta[sid]["doi"]:
                problems.append("source_url")
            if r.get("publication_date") != src_meta[sid]["publication_date"]:
                problems.append("publication_date")
            if not isinstance(r.get("page"), int) or not 1 <= r["page"] <= pages[sid]:
                problems.append("page")
        if problems:
            v1_fail.append({"record_id": r.get("record_id"), "problems": problems})
    out["V1_provenance"] = {"tested": len(recs), "pass": len(recs) - len(v1_fail),
                            "fail": len(v1_fail), "failures": v1_fail[:20]}

    # V2 — retrieval fitness of chunk text (NFR3 / FR1)
    classes = {r["record_id"]: classify(r) for r in recs}
    hard = [r["record_id"] for r in recs if not r["text"].strip() or len(r["text"]) > MAX_CHARS]
    flagged = [rid for rid, c in classes.items() if c != "content"]
    by_src = collections.defaultdict(collections.Counter)
    for r in recs:
        by_src[r["source_id"]][classes[r["record_id"]]] += 1
    first_bib = {}
    for r in recs:
        if classes[r["record_id"]] == "bibliography_or_backmatter" and r["source_id"] not in first_bib:
            first_bib[r["source_id"]] = {"record_id": r["record_id"], "page": r["page"]}
    out["V2_retrieval_fitness"] = {
        "tested": len(recs),
        "hard_fail_empty_or_over_500": len(hard),
        "pass_content": len(recs) - len(flagged) - len(hard),
        "warning_flagged_non_content": len(flagged),
        "by_source_and_class": {k: dict(v) for k, v in by_src.items()},
        "first_bibliography_chunk": first_bib,
        "flagged_examples": flagged[:5] + flagged[-5:],
    }

    lengths = [len(r["text"]) for r in recs]
    out["length_stats"] = {"min": min(lengths), "max": max(lengths),
                           "mean": round(sum(lengths) / len(lengths), 1),
                           "under_60_chars": [(r["record_id"], r["text"]) for r in recs if len(r["text"]) < 60]}

    # Page coverage (completeness)
    cov = {}
    for sid, n in pages.items():
        got = {r["page"] for r in recs if r["source_id"] == sid}
        cov[sid] = {"pages": n, "pages_with_chunks": len(got),
                    "missing_pages": [p for p in range(1, n + 1) if p not in got]}
    out["page_coverage"] = cov

    # Uniqueness
    exact = collections.Counter(norm(r["text"]) for r in recs)
    exact_dups = {k: v for k, v in exact.items() if v > 1}
    near = []
    sh = [(r["record_id"], shingles(r["text"])) for r in recs if len(r["text"]) >= 100]
    for i in range(len(sh)):
        for j in range(i + 1, len(sh)):
            a, b = sh[i][1], sh[j][1]
            jac = len(a & b) / len(a | b)
            if jac >= 0.8:
                near.append((sh[i][0], sh[j][0], round(jac, 2)))
    out["uniqueness"] = {"exact_duplicate_texts": len(exact_dups), "exact_examples": list(exact_dups)[:5],
                         "near_duplicate_pairs_jaccard_ge_0_8": near[:20], "near_duplicate_count": len(near)}

    # Residual page furniture
    furniture = re.compile(r"^\s*(1 3|Vol\.:\(0123456789\))\s*$|Appl\. Syst\. Innov\. 2024, 7, 11", re.M)
    out["residual_page_furniture"] = [r["record_id"] for r in recs if furniture.search(r["text"])][:20]
    out["residual_page_furniture_count"] = sum(1 for r in recs if furniture.search(r["text"]))
    out["hyphen_linebreak_artifacts"] = sum(1 for r in recs if re.search(r"\w-\n\w", r["text"]))

    # Timeliness
    out["timeliness"] = {sid: {"publication_date": m["publication_date"],
                               "age_years_at_audit": round((int(AUDIT_DATE[:4]) - int(m["publication_date"][:4]))
                                                           + (int(AUDIT_DATE[5:7]) - int(m["publication_date"][5:7])) / 12, 1)}
                         for sid, m in src_meta.items()}

    # Topic coverage over content chunks only
    content = [r for r in recs if classes[r["record_id"]] == "content"]
    tc = {}
    for name, pat in TOPICS.items():
        rx = re.compile(pat, re.I)
        tc[name] = {sid: sum(1 for r in content if r["source_id"] == sid and rx.search(r["text"]))
                    for sid in pages}
    out["topic_coverage_content_chunks"] = tc

    # Stratified manual-review sample (10 per source, fixed seed)
    rng = random.Random(SAMPLE_SEED)
    sample = []
    for sid in sorted(pages):
        pool = [r for r in recs if r["source_id"] == sid]
        sample += [{"record_id": r["record_id"], "page": r["page"], "class": classes[r["record_id"]],
                    "chars": len(r["text"]), "text_preview": r["text"][:160]}
                   for r in sorted(rng.sample(pool, SAMPLE_PER_SOURCE), key=lambda x: x["record_id"])]
    out["manual_review_sample"] = sample

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = {k: v for k, v in out.items() if k not in ("manual_review_sample",)}
    print(json.dumps(summary, indent=1, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main()
