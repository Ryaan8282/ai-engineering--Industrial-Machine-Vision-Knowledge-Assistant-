"""Topic 6: build config/approved_evidence_v1.json from the Topic 4 audit.

Lists the chunks the service must not use as evidence (bibliography, back matter and
numeric residue found in Topic 4) and the content chunks that hold flattened tables
(Topic 4 action P2). Standard library only.

Usage (from the repository root):
    python scripts/week6_build_approved_evidence.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from week4_quality_checks import MANIFEST, OUTPUT, classify, sha256  # noqa: E402

# The 20 non-content chunks on SRC-01 p. 23+ and SRC-02 p. 27+ that the V2 heuristic missed
# (docs/week4_data_quality_report.md, section 3).
MANUAL_BACKMATTER = (["SRC-01-00238", "SRC-01-00239", "SRC-01-00291", "SRC-01-00316", "SRC-02-00243"] + [f"SRC-01-{n:05d}" for n in range(375, 381)]
                     + [f"SRC-02-{n:05d}" for n in range(202, 210)] + ["SRC-02-00331"])


# Content chunks holding tables that were flattened in extraction, checked by reading them:
# SRC-01 p. 13 method table, SRC-02 p. 14 balance-score figure data, SRC-02 p. 15 dataset table.
TABLE_RECORDS = ["SRC-01-00156", "SRC-02-00108", "SRC-02-00114", "SRC-02-00115",
                 "SRC-02-00116", "SRC-02-00117"]


def main():
    records = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines()]
    flagged = {r["record_id"] for r in records if classify(r) != "content"}
    blocked = sorted(flagged | set(MANUAL_BACKMATTER))
    assert not set(TABLE_RECORDS) & set(blocked)
    out = {
        "version": "approved-evidence-v1",
        "corpus": OUTPUT.relative_to(ROOT).as_posix(),
        "corpus_sha256": sha256(OUTPUT),
        "manifest": MANIFEST.relative_to(ROOT).as_posix(),
        "topic4_gate": "GO WITH CONDITIONS (docs/week4_data_quality_report.md)",
        "records_total": len(records),
        "blocked_count": len(blocked),
        "blocked_basis": "Topic 4 rule V2 (automatic) plus the back-matter chunks listed by hand in the same report",
        "blocked_record_ids": blocked,
        "table_basis": "Topic 4 action P2: content chunks holding flattened tables",
        "table_record_ids": TABLE_RECORDS,
    }
    path = ROOT / "config" / "approved_evidence_v1.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(path.relative_to(ROOT), "| blocked:", len(blocked), "(automatic", len(flagged), ") | tables:", len(TABLE_RECORDS))


if __name__ == "__main__":
    main()
