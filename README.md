# Industrial Machine Vision Knowledge Assistant

> A planned retrieval-augmented generation (RAG) knowledge assistant to help students, beginner engineers, and researchers understand industrial machine vision using cited technical sources.

## Project Status

**AI Engineering semester project: Topic 5 (model selection) complete.** Topics 1–3 (scope, requirements, architecture and data pipeline) are documented and committed. The Topic 4 audit gave the prepared data a **GO WITH CONDITIONS** decision. In Topic 5, **`gemini-3.1-flash-lite`** (Gemini API) was selected as the language model service after a 10-item mini evaluation of three candidates. The full RAG application has **not yet been built or evaluated end to end**. See [PROGRESS.md](PROGRESS.md) for the milestone tracker.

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

## Week 1 Deliverables

- [Group observation sheet — ChatGPT](docs/week1_observation_sheet.md)
- [Conceptual AI system map — ChatGPT](docs/week1_system_map.png)
- [Individual project scope](docs/week1_project_scope.md)

The ChatGPT observation and system map are **Topic 1 group exercises**, not the architecture of the proposed industrial knowledge assistant.

## Weekly Progress

| Week | Focus | Deliverables | Status |
| --- | --- | --- | --- |
| 1 | AI system observation, conceptual system map, and semester project scope | [Observation sheet](docs/week1_observation_sheet.md), [system map](docs/week1_system_map.png), [project scope](docs/week1_project_scope.md) | Done |
| 2 | Requirements, evaluation criteria, and V1 architecture | [Requirements v1.1](docs/week2_requirements.md), [evaluation criteria](docs/week2_evaluation_criteria.md), [architecture and ADR-01 to ADR-04](docs/week2_architecture_decisions.md), [source inventory](docs/week2_source_inventory.md) | Done |
| 3 | Data ingestion, processing, validation, and lineage | [Pipeline notebook](notebooks/week3_pipeline.ipynb), [data inventory](docs/week3_data_inventory.md), [pipeline decisions](docs/week3_pipeline_decisions.md), [prepared JSONL and manifest](data/pipeline_v1/documents/) | Done locally. Colab rerun not verified |
| 4 | Data quality and responsible data practices | [Data Quality & Bias Report](docs/week4_data_quality_report.md), [check script](scripts/week4_quality_checks.py), [evidence](docs/week4_evidence/) | Done: **GO WITH CONDITIONS** |
| 5 | Model selection (build / buy / adopt / adapt) | [Model Selection Decision Record v1.0](docs/week5_model_selection_decision_record.md), [10-item private evaluation](evaluation/week5_private_eval.json), [results](evaluation/week5_evaluation_results.csv), [executed notebook](notebooks/week5_model_selection.ipynb) | Done: **selected `gemini-3.1-flash-lite`** |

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

## Repository Notes

- Store project documentation under `docs/` and update this README weekly.
- Keep API keys, passwords, private material, and unlicensed source PDFs out of the public repository.
- Engineering decisions and test evidence will be documented in later topics.
