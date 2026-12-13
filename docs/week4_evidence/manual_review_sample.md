# Topic 4 — Manual Review of the 20-Chunk Sample

**Audited output:** `data/pipeline_v1/documents/prepared_text.jsonl` (711 records)
**Sample:** 10 chunks per source, drawn with `random.Random(4)` by `scripts/week4_quality_checks.py` (record IDs listed in `docs/week4_evidence/week4_quality_checks.json`).
**Reviewer / date:** project audit, 13 Dec 2026.
**Method:** each chunk was read in full in the prepared JSONL. The judgements cover readability, the type of content and visible extraction artefacts. All 20 chunks were also found word for word on their labelled page of the original PDF (`week4_pdf_spotcheck.json`), and the two table chunks were compared with the rendered page.

| Record | Page | Heuristic class (V2) | Manual judgement | Observation |
|---|---:|---|---|---|
| SRC-01-00011 | 1 | content | **Non-content** (affiliation) | University address line. The heuristic **missed** this one (false negative) |
| SRC-01-00035 | 3 | content | Content | Explains the infrared/UV wavelengths. Starts mid-sentence ("source is mainly used…"), so the subject is in the previous chunk |
| SRC-01-00047 | 4 | content | Content | Explains back lighting and dome lighting. Coherent; refers to Fig. 2d/2e, which the chunk does not contain |
| SRC-01-00053 | 5 | content | Content (flattened table) | Rows of the illumination-mode table are merged into one paragraph. Still readable |
| SRC-01-00080 | 8 | content | Content | CCD vs CMOS. Contains the **time-sensitive claim** "CMOS image sensors are still in their early stages" (RAI3) |
| SRC-01-00121 | 11 | content | Content | Section heading "4.2 Classification" sits in the middle of the chunk. Acceptable |
| SRC-01-00156 | 13 | content | Content (**row boundaries lost**) | Text order matches the PDF table, but the next method name runs into the previous row: "…in the ⏎ frequency domain LBP It has…" |
| SRC-01-00203 | 18 | content | Content | FCN segmentation. Coherent |
| SRC-01-00246 | 23 | bibliography | Bibliography | Reference list entries 11–14 |
| SRC-01-00370 | 30 | bibliography | Bibliography | Reference list entries 272–275 |
| SRC-02-00031 | 4 | content | Content (table) | Table of literature search terms. Readable |
| SRC-02-00089 | 11 | content | Content | Which models are used for crack detection and quality inspection. Coherent |
| SRC-02-00114 | 15 | content | Content (**numeric table flattened**) | Dataset table: numbers are detached from their column headers, which risks misquoted figures |
| SRC-02-00142 | 18 | content | Content | Discussion of F1-scores. Coherent |
| SRC-02-00149 | 19 | content | Content | Localization F1. Coherent |
| SRC-02-00185 | 24 | content | Content (fragment) | A 169-character fragment that starts and ends mid-sentence. It has little meaning on its own |
| SRC-02-00206 | 27 | content | **Non-content** (appendix table) | List of Web of Science categories with "x" markers. The heuristic **missed** this one |
| SRC-02-00267 | 32 | bibliography | Bibliography | Reference entries 137–138 |
| SRC-02-00275 | 33 | bibliography | Bibliography | Reference entries 157–159 |
| SRC-02-00282 | 34 | bibliography | Bibliography | Reference entries 174–175 |

## Sample summary (Observed)

- **Explanatory content:** 13/20 chunks. **Non-content:** 7/20 (5 bibliography, 1 affiliation, 1 appendix category table).
- **Heuristic agreement:** the V2 heuristic matched the manual judgement on **18/20** chunks, with 2 false negatives and 0 false positives in the sample.
- **Extraction artefacts that affect meaning:** 2/20 (SRC-01-00156 lost table row boundaries, SRC-02-00114 flattened numeric table). Mid-sentence starts or ends: 4/20.
- The sample is small and cannot be generalised to all 711 chunks. The automated checks in `week4_quality_checks.json` cover the whole population.
