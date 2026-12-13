# Data Quality & Bias Report: Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 4 Lab · **Version:** 1.0 · **Audit date:** 13 December 2026
**Scope:** an audit and report of the Topic 3 output. No embeddings, retrieval, vector database or model calls were used.
**Labels:** **Observed** = checked in this audit · **Inferred risk** = plausible, not yet demonstrated · **N.V.** = Not Verified (the reason is given)

**Evidence used:**

- `scripts/week4_quality_checks.py`: a small additional check that uses only the Python standard library
- its output, `docs/week4_evidence/week4_quality_checks.json`
- the manual review in `docs/week4_evidence/manual_review_sample.md`
- `scripts/week4_pdf_spotcheck.py` and its output `docs/week4_evidence/week4_pdf_spotcheck.json`: every chunk compared with its source PDF page
- a rerun of the Week 3 pipeline on the original PDFs, recorded in `docs/week4_evidence/week3_pipeline_rerun.json`

---

## 1. Project and Data Overview

| Field | Record |
|---|---|
| Project and purpose | A beginner-oriented RAG assistant. It explains industrial machine-vision concepts using evidence from two approved papers, with citations. It is educational only and does not detect defects. |
| Two Topic 2 requirements | **FR3** needs a verifiable source title, link and page for each answer. Data needed: per-chunk `source_title`, `source_url` (DOI) and `page`, traced to the exact source file. **NFR3** (Hit@5 ≥ 80%) needs coherent, page-labelled passages that explain concepts. Bibliography lists and figure residue do not count. |
| Topic 3 pathway | **A: PDF/TXT.** Two academic PDFs become page-labelled JSONL chunks of at most 500 characters, using paragraph/block-aware splitting. |
| Audited output | **Topic 3 Part C** pipeline output `data/pipeline_v1/documents/prepared_text.jsonl`, with the matching manifest `data/pipeline_v1/documents/pipeline_manifest.json`. The per-source files are covered by the same manifest. The Part B files under `data/processed/` were git-ignored at audit time, so they were not audited separately. *Update, 13 Dec 2026:* they are now committed, and their SHA-256 checksums are byte-identical to the audited Part C files and to `data/week3_manifest.json`. |
| Sources and access | **SRC-01:** Ren et al., *State of the Art in Defect Detection Based on Machine Vision*. Published online 2021-05-26 (journal volume 2022). SHA-256 `2c475c39…`. **SRC-02:** Hütten et al., *Deep Learning for Automated Visual Inspection in Manufacturing and Maintenance*. Published 2024-01-22. SHA-256 `c872424b…`. Both are CC BY 4.0 (see §6). |
| Population and sample | The unit is **one JSONL chunk record**. The population is **711 records** (SRC-01: 380, SRC-02: 331, covering 31 + 38 = 69 pages). Automated checks ran on **all 711**. The manual review covered **20 chunks**, 10 per source, drawn at random with a fixed seed (`random.Random(4)`). |
| Limitations | The original PDFs (SHA-256 matching the manifest) are kept locally in `data/raw/` and are not published. Text checks against the PDF pages compare extracted text, so they cannot judge figures or the visual layout of tables. The 20-chunk manual sample is too small to support claims about the whole dataset. |

**Checkpoint A1:** chunks inherit their `source_title`, DOI and `page` from extraction. If any of these were missing, **FR3/RAI2** citations could not be produced or checked. If explanatory text were lost or drowned out by reference lists, **NFR3** retrieval and **FR1** answers would fail for the affected topics.

## 2. Five-Dimension Quality Scorecard

| Dimension | Finding | Sample / evidence | Impact on the task | Decision |
|---|---|---|---|---|
| **Completeness** | **Observed:** every record has all 12 required fields filled in. Every page of both PDFs has at least one chunk (31/31 and 38/38). Whether all text on each page made it into the chunks was not measured; the check runs from chunk to page only. | `V1_provenance` (711/711); `page_coverage` (no missing pages) | Page-level coverage supports FR3 citations. Figures and images are not extracted (text-only pipeline). | **Pass** |
| **Consistency** | **Observed:** the repository disagrees with itself about the chunk count. The committed output and its manifest say **711** (380 + 331) and **3** chunks under 60 characters. `docs/week3_data_inventory.md`, `docs/week3_pipeline_decisions.md` and the proposal say **663** (343 + 320) and **6** short chunks. The output checksums **match** the manifest. **Rerunning the unchanged Week 3 notebook on the original PDFs** (Linux, PyMuPDF 2.2) produced **byte-identical** outputs: 711 chunks, the same SHA-256 for all 3 files. **711 is therefore the correct count**; 663 came from an earlier run before the final cleanup settings. | `output_checksums_match_manifest` = true (3/3); `week3_pipeline_rerun.json` | The Week 3 write-up and proposal quote the earlier run's figures, so 711 is used from Topic 4 onwards. | **Pass** (resolved) |
| **Accuracy** | **Observed:** 2 of the 20 sampled chunks have extraction artefacts that change meaning. In SRC-01-00156, table row boundaries are lost, so the next method name (LBP) runs into the previous row's description. In SRC-02-00114, a numeric dataset table is flattened so numbers are detached from their headers. In SRC-02-00002, licence sidebar text is merged with the paper title. **Against the PDFs:** 710/711 chunks appear word for word on their labelled page and the remaining one (SRC-01-00001, title page) matches 80%+ after page furniture was removed. All 20 sampled chunks match exactly. | `manual_review_sample.md`; `week4_pdf_spotcheck.json`; `hyphen_linebreak_artifacts` = 0 | Text and page labels are faithful. Answers that quote table values (dataset sizes, scores) still risk being wrong, which affects NFR2 and RAI2. | **Warning** (tables) |
| **Timeliness** | **Observed:** at the audit date the sources are **5.6 years** (SRC-01) and **2.9 years** (SRC-02) old, and every record has a `publication_date`. SRC-01 contains **21** content chunks that use words like "currently", "recent" or "state of the art", e.g., SRC-01-00080: "CMOS image sensors are still in their early stages". | `timeliness`; topic scan in §4 | Answers that present 2021 statements as current would breach **RAI3**. | **Warning** |
| **Uniqueness** | **Observed:** **0** exact duplicates. **0** near-duplicate pairs (Jaccard ≥ 0.8 on 5-word shingles of chunks of 100+ characters). Record IDs are unique (711/711). | `uniqueness` | Retrieval results will not be crowded by repeated passages. | **Pass** |

## 3. Validation Findings

| Rule | Risk / requirement | Condition and evidence source | Action if failed |
|---|---|---|---|
| **V1: Provenance completeness** | A missing or wrong citation (FR3, RAI2) | All required fields are non-empty. `record_id` matches `SRC-0[12]-NNNNN` and is unique. `source_sha256`, `source_url` and `publication_date` equal the manifest entry for that `source_id`. `page` is an integer from 1 to the manifest page count. Checked on **all records**. | **Hard fail.** Stop indexing and regenerate from the pipeline. |
| **V2: Retrieval fitness** | Non-explanatory text crowding out relevant passages (NFR3, FR1) | Text is non-empty and ≤ 500 characters (**hard fail** otherwise). The chunk is flagged as **non-content** if it has ≥ 2 citation patterns (APA/MDPI reference formats, `[CrossRef]`, DOI URLs) or if under 50% of its non-space characters are letters. Checked on **all records**. | **Warning.** Tag and exclude from the retrieval index. Never delete from the source-traceable JSONL. |

| Rule | Items tested | Observed passes / fails / N.V. | Failure example | Decision |
|---|---:|---|---|---|
| **V1** | 711 | **711 pass / 0 fail / 0 N.V.** | none | Provenance is fit for FR3/RAI2 citation metadata. Page numbers were also confirmed against the PDFs (711/711 found on the labelled page). |
| **V2** | 711 | **0 hard fails. 455 pass as content. 256 flagged (36.0%).** SRC-01 has 134 flagged as bibliography or back matter. SRC-02 has 121 flagged as bibliography or back matter and 1 as numeric residue. | SRC-01-00246 (reference list, p. 23); SRC-02-00091 (model-count table, p. 12) | **Keep with warning.** Add a `content_type` tag before indexing. In the manual sample the heuristic agreed on **18/20**, with 2 false negatives (an affiliation line and an appendix table). It also misses **20** back-matter chunks on those pages, such as acknowledgements, author biographies, publisher notes and the SRC-02 Appendix A category table (SRC-01-00238, SRC-01-00375 to 00380, SRC-02-00202 to 00209, SRC-02-00331). The true non-content share is therefore about **276/711 (39%)**, and a short manual review of pages ≥ 23 (SRC-01) and ≥ 27 (SRC-02) is required. |

## 4. Duplicate, Anomaly and Coverage Findings

- **Duplicates:** none found (see §2).
- **Anomalies (Observed):**

  - About **36–39%** of chunks are reference lists or back matter: 256 were flagged automatically and 20 more were found by hand. Apart from 3 chunks, they all fall from SRC-01 p. 23 and SRC-02 p. 27 onwards.
  - 3 chunks are short (< 60 characters), and all three are genuine section headings. They are kept because a small item is not automatically wrong.
  - 2 chunks still contain journal header lines (SRC-02-00001 and SRC-02-00011, both on page 1). This is acceptable.
  - Mid-sentence boundaries appear in 4/20 sampled chunks, which is a consequence of the 500-character cap.
- **Coverage** of two task-relevant categories, counted over the 455 content chunks:

| In-scope category | Expected evidence | Observed evidence / gap | Possible downstream effect |
|---|---|---|---|
| **Illumination and image acquisition** (FR1/FR2 fundamentals, e.g., bright-field vs dark-field) | Explanatory passages in both sources | **Observed:** illumination appears in 55 chunks from SRC-01 and 1 from SRC-02. Camera/sensor/acquisition terms appear in 44 from SRC-01 and 2 from SRC-02. | Fundamentals depend on a **single source** from 2021. Comparisons cannot be corroborated, and dated claims (CCD vs CMOS) cannot be cross-checked. |
| **PCB / AOI / AXI inspection** (named in the Week 1 domain and the README) | Passages that define AOI, AXI and PCB inspection | **Observed:** "AOI" appears in **0** chunks and "AXI" in **0**. PCB appears in 4 (all SRC-01), X-ray in 3 (all SRC-01), solder in 1. SRC-02's use cases lean towards cracks and damage (28 content chunks mention cracks) and towards maintenance (22). | AOI/AXI questions will mostly be **insufficient evidence** cases (FR4/RAI1). This is a gap in the corpus, not something the model can fix. |

Deep learning is balanced (52 chunks from SRC-01, 57 from SRC-02). These counts come from a keyword scan and show where evidence is concentrated. They do not measure answerability. Whether the sources contain the evidence each answer needs is N.V. until the test set is built and verified against the sources.

## 5. Bias Assessment

**Pipeline-induced (Observed, measured on all records):** the Topic 3 decision to chunk *every* page, including reference lists and appendices, produced a **36–39% share of non-explanatory chunks**. Reference entries are dense with technical keywords such as "deep learning", "crack detection" and "YOLO", so a similarity search will **plausibly rank them above explanatory passages**. This is an inferred risk that the Topic 7 Hit@5 test will confirm or rule out. It could lower NFR3, and the assistant might cite a bibliography entry as if it were supporting evidence, which would breach RAI2. **Control:** add a `content_type` tag during preparation, exclude non-content from the index, and keep the excluded chunks in the JSONL for lineage.

**Representation and historical (Inferred risk):**
- Fundamentals rest on one 2021 review.
- SRC-02's 196-paper survey leans towards crack/damage and infrastructure use cases rather than electronics.

Answers may therefore present one source's view, or an older one, as general or current practice. **Control:** add RAI3 date qualifiers to the generation prompt, and route AOI/AXI questions through the insufficient-evidence path. Adding a source on PCB inspection is a future option that would be recorded as a change to the corpus.

*Fairness or accuracy at the system level is not claimed here. That is left for the Topic 8 evaluation.*

## 6. Privacy, Rights and Governance

| Question | Finding |
|---|---|
| **Provenance and version** | **Observed:** each record carries its `source_sha256`, DOI and publication date, and these match `pipeline_manifest.json` (V1 711/711). The output SHA-256 checksums match the manifest (3/3). The pipeline version is `week3-v1` and the cleanup version is `v1.1-known-footer-and-orphan-tail`. |
| **Rights and permissions** | **Observed in the extracted text:** SRC-01-00239 says "licensed under a Creative Commons Attribution 4.0 International License". SRC-02-00002 says "Creative Commons Attribution (CC BY) license". Attribution is kept in every record. Rights to separately credited third-party figures are **N.V.**, but figures are not extracted, because the pipeline handles text only. |
| **Privacy and sensitive data** | **Observed:** there is no user or customer personal data. The corpus does contain authors' names, affiliations and short biographies (SRC-01-00376 to 00380). These are public professional information from published papers and are not needed for the task. **Safeguard:** exclude them from the retrieval index as back matter. |
| **Consent / collection basis** | Not applicable to individuals. The data is published open-access literature used under its CC BY licence, not data collected from people. |
| **Ongoing maintenance** | **Owner:** Ryan, the project developer. **Triggers for revalidation:** any change of source PDF (SHA-256 mismatch), any change to the chunking or cleanup configuration, any new source (NFR4), or a mismatch between the documented and manifest counts. **Required action:** keep the original PDFs out of the public repository (they stay git-ignored), as now. |

## 7. Mitigation and Impact on Requirements

| Priority | Action | Owner / when | Requirements affected | Residual risk |
|---|---|---|---|---|
| **P1** | Add a `content_type` tag (content / bibliography / back matter / figure-table residue) to the pipeline. Manually confirm the tag for pages ≥ 23 (SRC-01) and ≥ 27 (SRC-02), then exclude non-content from the index. | Ryan, before indexing in Topic 7 | NFR3, RAI2, FR1 | Some table-heavy content chunks stay noisy |
| **P2** | Keep numeric tables out of direct quotation: when an answer relies on a flattened table chunk, cite it but tell the user to check the table in the paper. Revisit if a table-aware extractor is added. | Ryan, Topic 6 prompt design | NFR2, RAI2 | Table-based answers stay weaker than prose answers |

Remaining risks: flattened tables are a risk to numeric answers. AOI/AXI coverage is missing. SRC-01's "current" statements are dated.

## 8. Quality-Gate Decision

**Decision: GO WITH CONDITIONS** for `data/pipeline_v1/documents/prepared_text.jsonl` (711 records, manifest `week3-v1`). This covers its use as **static evidence in the Topic 5 model mini-evaluation** and as **input to Topic 7 indexing**.

**Evidence:**

1. V1 provenance passed 711/711, and the output checksums match the manifest 3/3. Citation metadata is sound.
2. Both sources are CC BY 4.0, observed in the extracted text, and the corpus contains no personal data needed for the task.
3. A rerun of the Week 3 pipeline reproduced the output byte for byte (711 chunks), and 711/711 chunks were found on their labelled PDF page.
4. V2 flagged 256/711 (36%) non-explanatory chunks, with about 20 more found by hand, and numeric tables are flattened. These are the reasons for the conditions.

**Conditions:**

- **(C1)** Before indexing: complete P1.
- **(C2)** Topic 5 static evidence may use only chunks that passed V2 as content and were read by hand. Apply P2 in Topic 6.
- **(C3)** Route AOI/AXI and "latest technology" questions to the FR4/RAI1 and RAI3 behaviours.

**Re-review triggers:** a change of source checksum or a new source, a change to the chunking or cleanup configuration, a rerun count other than 711, or a Topic 7 Hit@5 below 80% where bibliography chunks dominate the top 5.
