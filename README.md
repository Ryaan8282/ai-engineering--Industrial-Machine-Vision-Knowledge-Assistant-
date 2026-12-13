# Industrial Machine Vision Knowledge Assistant

> A planned retrieval-augmented generation (RAG) knowledge assistant to help students, beginner engineers, and researchers understand industrial machine vision using cited technical sources.

## Project Status

**AI Engineering semester project, last updated 13 December 2026. Topics 1–5 are complete; Topic 6 is next.**

- Topics 1–3 (scope, requirements, architecture and data pipeline) are documented and committed.
- The Topic 4 audit gave the prepared data a **GO WITH CONDITIONS** decision.
- In Topic 5, **`gemini-3.1-flash-lite`** (Gemini API) was selected as the language model service.

The full RAG application has **not yet been built or evaluated end to end**. The detailed milestone tracker is in [PROGRESS.md](PROGRESS.md).

## Progress at a Glance

| Week / Topic | Focus | Required deliverables | Status |
| --- | --- | --- | --- |
| 1 | AI system observation, system map, project scope | ✅ [Observation sheet](docs/week1_observation_sheet.md) · ✅ [System map](docs/week1_system_map.png) · ✅ [Project scope](docs/week1_project_scope.md) · ✅ README | ✅ Done |
| 2 | Requirements, evaluation criteria, V1 architecture | ✅ [Requirements v1.1](docs/week2_requirements.md) · ✅ [Evaluation criteria](docs/week2_evaluation_criteria.md) · ✅ [Architecture + ADR-01 to ADR-04](docs/week2_architecture_decisions.md) · ✅ [Architecture diagram](docs/week2_architecture_v1.png) ([.drawio](docs/week2_architecture_v1.drawio)) · ✅ [Source inventory](docs/week2_source_inventory.md) | ✅ Done |
| 3 | Data ingestion, processing, validation, lineage | ✅ [Pipeline notebook](notebooks/week3_pipeline.ipynb) · ✅ [Data inventory](docs/week3_data_inventory.md) · ✅ [Pipeline decisions](docs/week3_pipeline_decisions.md) · ✅ [Pipeline diagram](docs/week3_pipeline_diagram.png) ([.drawio](docs/week3_pipeline_diagram.drawio)) · ✅ [Part C output + manifest](data/pipeline_v1/documents/) · ✅ [Part B manifest](data/week3_manifest.json) · ⚠️ Part B files in `data/processed/` are git-ignored | ✅ Done locally · ⚠️ Colab rerun not verified |
| 4 | Data quality and responsible data practices | ✅ [Data Quality & Bias Report](docs/week4_data_quality_report.md) (8 sections) · ✅ [Check script](scripts/week4_quality_checks.py) · ✅ [Evidence](docs/week4_evidence/) · ✅ README gate + actions · ✅ PDF for e-learning (submitted separately) | ✅ Done: **GO WITH CONDITIONS** |
| 5 | Model selection (build / buy / adopt / adapt) | ✅ [MSDR v1.0](docs/week5_model_selection_decision_record.md) (10 sections) · ✅ [10-item private evaluation](evaluation/week5_private_eval.json) · ✅ [Results CSV](evaluation/week5_evaluation_results.csv) · ✅ [Executed notebook](notebooks/week5_model_selection.ipynb) · ✅ [Raw outputs](evaluation/week5_raw_outputs.jsonl) and [scores](evaluation/week5_manual_scores.json) · ✅ PDF for e-learning (submitted separately) | ✅ Done: **selected `gemini-3.1-flash-lite`** · ⚠️ scores await owner review |
| 6 | Prompt/context engineering and guardrails | Reuse the Topic 5 baseline | ⏳ Not started |
| 7 | RAG: embeddings, vector store, retrieval (Hit@5) | Needs the Topic 4 non-content filter first | ⏳ Not started |
| 8 | Formal system evaluation (40 / 20 / 10 / 10 sets, NFR1–4, RAI1–3) | — | ⏳ Not started |

The Week 1 ChatGPT observation and system map are **Topic 1 group exercises**. They are not the architecture of this assistant.

### Open actions

| # | Action | From | Needed before |
| --- | --- | --- | --- |
| 1 | Rerun the Week 3 pipeline on the source PDFs and settle the chunk count: 711 in the committed manifest vs 663 in the Week 3 docs and proposal | Topic 4 (P2) | Topic 7 |
| 2 | Spot-check sampled chunks against the original PDF pages (accuracy is Not Verified) | Topic 4 (P2) | Topic 7 |
| 3 | Tag bibliography and back-matter chunks (36%) and exclude them from the index | Topic 4 (P1) | Topic 7 |
| 4 | Verify the Week 3 pipeline in Colab | Topic 3 | Topic 7 |
| 5 | Review the Topic 5 rubric scores in [`week5_manual_scores.json`](evaluation/week5_manual_scores.json) | Topic 5 | Topic 6 |
| 6 | Topic 6 prompt fixes: date caveats only for questions about currentness; distinct wording for out-of-scope vs insufficient-evidence answers (FR4); ADR-02 scope screen; structured citations (ADR-03) | Topic 5 | Topic 6 |

## Problem Statement

Industrial machine vision covers automated optical inspection (AOI), automated X-ray inspection (AXI), image processing, computer vision, and deep learning. Relevant technical information is distributed across research papers, equipment documentation, and practical technical guides, making it difficult for students and beginner engineers to find, understand, and compare inspection approaches efficiently.

The proposed solution is a domain-focused AI knowledge assistant that retrieves relevant information from approved technical documents and produces understandable, source-supported explanations.

## Evidence of the Problem

- *Enhancing printed circuit boards operational efficiency through multimodal RAG chatbots* (2026), https://doi.org/10.1016/j.array.2026.100881 — discussed in the Week 1 scope as relevant to understanding and accessing equipment documentation.
- *TechDocRAG: Relation-Preserving RAG for Technical Documents* (2026), https://doi.org/10.3390/ai7050161 — discussed in the Week 1 scope as relevant to structured technical document retrieval across text, figures, and tables.

These sources motivate the project; the Week 1 materials do not establish measured performance of this proposed assistant.

## Initial Related Work / Existing Approaches

| Study | Link | Limitation considered in Week 1 |
| --- | --- | --- |
| Multimodal RAG Chatbots for PCB Manufacturing (2026) | https://doi.org/10.1016/j.array.2026.100881 | Relies on confidential, equipment-specific documentation |
| Document GraphRAG (2025) | https://doi.org/10.3390/electronics14112102 | Complex implementation and document extraction challenges |
| TechDocRAG (2026) | https://doi.org/10.3390/ai7050161 | Depends on accurate document parsing |

## Engineering Gap / Limitation

Existing technical RAG approaches may be complex or tightly tied to particular equipment and document collections. This project explores a beginner-friendly, document-grounded assistant built around publicly accessible industrial machine vision knowledge. The practical gap and measurable targets were refined in Topic 2 (see [requirements v1.1](docs/week2_requirements.md) and [evaluation criteria](docs/week2_evaluation_criteria.md)). This is an applied engineering opportunity, not a new RAG algorithm.

## Project Objectives

- **O1:** Design a document-grounded AI assistant for industrial machine vision knowledge retrieval.
- **O2:** Develop a RAG-based question-answering system that provides understandable explanations with source citations.
- **O3:** Evaluate retrieval relevance, answer correctness, evidence grounding, response time and responsible behaviour (refined in Week 2, see [requirements v1.1](docs/week2_requirements.md)).

## Target Users

- Students learning industrial machine vision
- Beginner machine vision engineers
- Researchers exploring industrial inspection technologies

## Approved Knowledge Sources (V1 corpus)

| ID | Source | Published | Licence |
|---|---|---|---|
| SRC-01 | Ren, Fang, Yan & Wu, *State of the Art in Defect Detection Based on Machine Vision*, https://doi.org/10.1007/s40684-021-00343-6 | Online 26 May 2021 (journal volume 2022) | CC BY 4.0 |
| SRC-02 | Hütten et al., *Deep Learning for Automated Visual Inspection in Manufacturing and Maintenance: A Survey of Open-Access Papers*, https://doi.org/10.3390/asi7010011 | 22 January 2024 | CC BY 4.0 |

The Week 1 candidates from Cognex and National Instruments were not adopted. The Cognex guide was inaccessible and vendor-specific (see `docs/week2_source_inventory.md`). Source PDFs are kept out of the repository (`data/raw/` is git-ignored).

## Responsible AI Considerations

- **Hallucination:** Ground answers in retrieved documents and provide citations.
- **Incorrect citations:** Evaluate whether cited sources really support generated claims.
- **Outdated information:** Track source publication dates and plan for knowledge-base updates.

## Decision Details

### Topic 4 quality gate: GO WITH CONDITIONS

The gate applies to `data/pipeline_v1/documents/prepared_text.jsonl` (711 chunks):
- **V1 provenance check:** 711/711 records passed.
- **V2 retrieval-fitness check:** 256 of 711 chunks (36%) are flagged as reference lists or back matter.
- **No duplicate chunks** were found.
- **Licence:** both sources are CC BY 4.0.

**Unresolved actions:**
1. **Exclude non-content chunks from indexing.** Tag bibliography and back-matter chunks so they stay out of the retrieval index, before Topic 7.
2. **Settle the chunk count.** Rerun the pipeline on the source PDFs to settle 711 (committed manifest) vs 663 (Week 3 docs and proposal), then update the Week 3 docs.
3. **Spot-check against the PDFs.** Check sampled chunks against the original PDF pages, since accuracy is currently Not Verified.
4. **Route coverage gaps to limitation answers.** AOI/AXI is not covered (0 mentions), so those questions go to insufficient-evidence answers. Answers drawing on the 2021 source need date qualifiers (RAI3).

### Topic 5 decision: SELECTED `gemini-3.1-flash-lite`

| Candidate | Task success | Median / max latency | Hard filters |
|---|---|---|---|
| A `gemini-3.8-flash` | 8/10 | 73.5 s / 102.8 s | Fails latency (H4) |
| **B `gemini-3.1-flash-lite`** | **10/10** | **1.25 s / 9.69 s** | **Passes all** |
| C `Qwen3-4B-Instruct-2507` (open weights, T4 GPU) | 5/10 | 9.65 s / 14.69 s | Fails latency and quality (H4, H5) |

The scores come from a single reviewer and await Ryan's review. Open actions for Topic 6:
- Apply date caveats only to questions about currentness.
- Give out-of-scope and insufficient-evidence answers distinct wording (FR4).
- Add the ADR-02 scope screen.
- Add automated citation checks (ADR-03).

## Repository Structure

```
docs/            weekly lab reports, diagrams, ADRs (week1_* … week5_*), Topic 4 evidence
data/            week3_manifest.json (Part B lineage) and pipeline_v1/documents/ (Part C JSONL output + manifest)
notebooks/       week3_pipeline.ipynb (ETL), week5_model_selection.ipynb (executed model evaluation)
scripts/         week4_quality_checks.py, week5_build_eval.py, week5_summarise.py (standard library only)
evaluation/      Topic 5 private evaluation spec, raw outputs, scores, results and summary
PROGRESS.md      milestone tracker
```

## Repository Notes

- Store project documentation under `docs/` and update this README weekly.
- Keep API keys, passwords, private material and unlicensed source PDFs out of the public repository. The Gemini API key lives only in Colab Secrets.
- Source PDFs (`data/raw/`) and the Part B copies (`data/processed/`) are git-ignored by design. The Part C copies in `data/pipeline_v1/documents/` have the same SHA-256 checksums as the Part B entries in `data/week3_manifest.json`.
