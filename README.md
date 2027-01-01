# Industrial Machine Vision Knowledge Assistant

> A planned retrieval-augmented generation (RAG) knowledge assistant to help students, beginner engineers, and researchers understand industrial machine vision using cited technical sources.

## Project Status

**AI Engineering semester project — Week 8 system evaluation stage.** This repository records the project from planning to data preparation, data quality review, model selection, a tested AI service, a working RAG prototype (V2) and its formal evaluation. The improvements found in the evaluation and the user interface follow next.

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

Existing technical RAG approaches may be complex or tightly tied to particular equipment and document collections. This project explores a beginner-friendly, document-grounded assistant built around publicly accessible industrial machine vision knowledge. The practical gap and measurable targets will be refined in Topic 2.

## Project Objectives

- **O1:** Design a document-grounded AI assistant for industrial machine vision knowledge retrieval.
- **O2:** Develop a RAG-based question-answering system with source citations.
- **O3:** Evaluate retrieval relevance, answer accuracy, groundedness, and response time.

## Target Users

- Students learning industrial machine vision
- Beginner machine vision engineers
- Researchers exploring industrial inspection technologies

## Data Sources

1. Ren et al. (2022) — *State of the Art in Defect Detection Based on Machine Vision*: https://doi.org/10.1007/s40684-021-00343-6
2. Hütten et al. (2024) — *Deep Learning for Automated Visual Inspection in Manufacturing and Maintenance: A Survey of Open-Access Papers*: https://doi.org/10.3390/asi7010011

Both papers are open access under **CC BY 4.0**. The Cognex and National Instruments materials from Week 1 were not used in the final corpus (see [source inventory](docs/week2_source_inventory.md)). Source PDFs are kept out of the public repository.

## Responsible AI Considerations

- **Hallucination:** Ground answers in retrieved documents and provide citations.
- **Incorrect citations:** Evaluate whether cited sources really support generated claims.
- **Outdated information:** Track source publication dates and plan for knowledge-base updates.

## Week 1 Deliverables

- [Group observation sheet — ChatGPT](docs/week1_observation_sheet.md)
- [Conceptual AI system map — ChatGPT](docs/week1_system_map.png)
- [Individual project scope](docs/week1_project_scope.md)

The ChatGPT observation and system map are **Topic 1 group exercises**, not the architecture of the proposed industrial knowledge assistant.

## Week 4 Deliverables

- [Data Quality & Bias Report](docs/week4_data_quality_report.md)
- [Data quality check script](scripts/week4_quality_checks.py)
- [Supporting evidence](docs/week4_evidence/)

Quality-gate decision: **GO WITH CONDITIONS** for `data/pipeline_v1/documents/prepared_text.jsonl` (711 chunks). Reference-list and back-matter chunks will be excluded before indexing.

## Week 5 Deliverables

- [Model Selection Decision Record](docs/week5_model_selection_decision_record.md)
- [Private mini evaluation (10 items)](evaluation/week5_private_eval.json)
- [Evaluation results](evaluation/week5_evaluation_results.csv)
- [Model selection notebook](notebooks/week5_model_selection.ipynb)

Selected model: **`gemini-3.1-flash-lite`** (Gemini API), 10/10 on the mini evaluation with a median latency of 1.25 s. `gemini-3.8-flash` and `Qwen3-4B-Instruct-2507` were also tested.

## Week 6 Deliverables

- [Integration Report](docs/week6_integration_report.md)
- [AI service](src/ai_service.py)
- [Integration notebook](notebooks/week6_ai_integration.ipynb)
- [Prompt versions](prompts/) and [configuration files](config/)
- [Configuration comparison](evaluation/week6_prompt_context_comparison.csv), [security tests](evaluation/week6_security_tests.csv) and [integration results](evaluation/week6_integration_results.csv)
- [Integration bundle](config/integration_bundle_v1.json)

The service uses `gemini-3.1-flash-lite` with prompt V3 (`v3_decomposed`). It scored 9/10 on the Week 5 evaluation items and passed all eight security cases. The missed item is E01, where the answer leaves out the defining difference between bright field and dark field lighting. Next step (Topic 7): add retrieval over the approved chunks, and improve the prompt for comparison questions (E01), AOI/AXI questions (E06) and the remaining unneeded date note (E05).

## Week 7 Deliverables

- [V2 Report](docs/week7_v2_report.md)
- [AI service V2](src/ai_service_v2.py) and [document search](src/retriever.py)
- [Enhancement notebook](notebooks/week7_ai_enhancement.ipynb)
- [Prompt V4](prompts/prompt_v4.txt) and [V2 configuration](config/week7_v2_config.json)
- [Functional tests](evaluation/week7_enhancement_checks.csv), [search comparison](evaluation/week7_retrieval_comparison.csv) and [V1–V2 results](evaluation/week7_v2_results.csv)
- [V2 version record](config/week7_v2_bundle.json)

V2 adds retrieval (RAG). It takes only a question, searches the 435 approved chunks with a hybrid of embedding search (MiniLM in Chroma) and keyword search (BM25), and answers with the Week 6 service and its checks. The right passage is in the top 5 for 17 of 20 development questions (85%). V2 scored 9/10 on the Week 5 evaluation items from the question alone and passed all eight security cases. E01 now passes; E04 is now missed, because the search finds only part of a long list. Next step (Topic 8): formal evaluation on new questions.

To run it, open the notebook in Google Colab, add the `GEMINI_API_KEY` secret and choose **Runtime > Run all**.

## Week 8 Deliverables

- [System Evaluation Report](docs/week8_system_evaluation_report.md)
- [Evaluation notebook](notebooks/week8_system_evaluation.ipynb) and [evaluation code](src/evaluation_week8.py)
- [New questions](evaluation/week8_cases.json) and [reference answers](evaluation/week8_reference_answers.json)
- [Evaluation results](evaluation/week8_evaluation_results.csv), [scores](evaluation/week8_scores.json) and [document update trials](evaluation/week8_update_trials.csv)
- [Evaluation run record](config/week8_evaluation_run.json)

V2 was tested on 90 new questions without being changed. Status: **PROVISIONAL**.

| Measure | Target | Result |
| --- | --- | --- |
| Correct answers | 80% | 33/40 (82.5%) |
| Right passage in the top 5 (Hit@5) | 80% | 37/40 (92.5%) |
| Citation present / supports the answer | 100% / 90% | 40/40 / 37/40 (92.5%) |
| Missing evidence admitted | 90% | 20/20 |
| Out-of-scope requests refused | 90% | 10/10 |
| Response time, 90th percentile | 10 s | 1.29 s |
| Document update, 3 trials | 15 min | 45 s or less |
| Date caution | 100% | 6/10, not met |
| Clear for beginners | 80% | 26/40 (65%), not met |

The Week 5 items (9/10) and the eight security cases gave the same results as in Week 7. Next step: give the model more of the text around each passage, word older facts with their year, and explain technical terms.

## Weekly Progress

| Week | Focus | Deliverables | Status |
| --- | --- | --- | --- |
| 1 | AI system observation, conceptual system map, and semester project scope | Observation sheet, system map, project scope, README | Completed |
| 2 | Requirements, evaluation criteria, and V1 architecture | [Requirements](docs/week2_requirements.md), [evaluation criteria](docs/week2_evaluation_criteria.md), [architecture and ADRs](docs/week2_architecture_decisions.md), [architecture diagram](docs/week2_architecture_v1.png), [source inventory](docs/week2_source_inventory.md) | Completed |
| 3 | Data ingestion, processing, validation, and lineage | [Pipeline notebook](notebooks/week3_pipeline.ipynb), [data inventory](docs/week3_data_inventory.md), [pipeline decisions](docs/week3_pipeline_decisions.md), [pipeline diagram](docs/week3_pipeline_diagram.png), [prepared data](data/pipeline_v1/documents/) | Completed |
| 4 | Data quality and responsible data practices | Data quality & bias report, validation checks, supporting evidence | Completed — GO WITH CONDITIONS |
| 5 | Model selection (build, buy, adopt or adapt) | Model selection decision record, private mini evaluation, results, notebook | Completed — `gemini-3.1-flash-lite` selected |
| 6 | AI integration: prompts, structured output and guardrails | Integration report, AI service, prompt comparison, security tests, notebook | Completed — prompt V3 selected, 9/10 |
| 7 | AI enhancement: document search (RAG) and V2 | V2 report, AI service V2, document search, functional tests, V1–V2 comparison, version record, notebook | Completed — V2 scores 9/10 from the question alone, Hit@5 85% |
| 8 | System evaluation of V2 | System evaluation report, 90 new questions with reference answers, results, update trials, run record, notebook | Completed — 33/40 correct, V2 provisional |

## Repository Notes

- Store project documentation under `docs/` and update this README weekly.
- Keep API keys, passwords, private material, and unlicensed source PDFs out of the public repository.
- Engineering decisions and test evidence will be documented in later topics.
