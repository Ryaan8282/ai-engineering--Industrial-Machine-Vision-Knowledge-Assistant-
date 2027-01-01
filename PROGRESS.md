# Progress — Industrial Machine Vision Knowledge Assistant

_Last updated: 2 Jan 2027_

## Milestones (aligned to course topics)

| # | Milestone | Status | Evidence / deliverable |
|---|---|---|---|
| M1 | Topic 1: scope, sources, observation sheet | ✅ Done | `docs/week1_*` |
| M2 | Topic 2: requirements v1.1, evaluation criteria, V1 architecture, ADR-01 to ADR-04 | ✅ Done | `docs/week2_*` |
| M3 | Topic 3: ETL pipeline (PyMuPDF, block-aware 500-char chunks, JSONL, lineage manifests) | ✅ Done | `notebooks/week3_pipeline.ipynb`, `data/pipeline_v1/documents/` |
| M4 | Proposal report + presentation | ✅ Done | Submitted outside the repo |
| M5 | **Topic 4: Data Quality & Bias Report**: audit of the 711-chunk output. Gate: **GO WITH CONDITIONS** | ✅ Done (conditions P1–P2 carried into Topics 6–7) | [`docs/week4_data_quality_report.md`](docs/week4_data_quality_report.md), [`scripts/week4_quality_checks.py`](scripts/week4_quality_checks.py), [`docs/week4_evidence/`](docs/week4_evidence/) |
| M6 | **Topic 5: Model Selection Decision Record v1.0**. **Selected `gemini-3.1-flash-lite`** (10/10, median 1.25 s). A `gemini-3.8-flash`: 8/10, fails latency. C `Qwen3-4B`: 5/10 | ✅ Done | [`docs/week5_model_selection_decision_record.md`](docs/week5_model_selection_decision_record.md), [`evaluation/`](evaluation/), [`notebooks/week5_model_selection.ipynb`](notebooks/week5_model_selection.ipynb) |
| M7 | **Topic 6: AI integration**. Service with structured output and guardrails; three prompts compared. **Selected V3** (9/10, median 0.91 s); 8/8 security cases passed | ✅ Done | [`docs/week6_integration_report.md`](docs/week6_integration_report.md), [`src/ai_service.py`](src/ai_service.py), [`notebooks/week6_ai_integration.ipynb`](notebooks/week6_ai_integration.ipynb), [`config/integration_bundle_v1.json`](config/integration_bundle_v1.json) |
| M8 | **Topic 7: RAG (V2)**. Hybrid search (MiniLM in Chroma + BM25) over 435 chunks, Hit@5 17/20 on development questions. V2 scores 9/10 from the question alone; 8/8 security cases passed. Status: provisional, ready for Topic 8 | ✅ Done | [`docs/week7_v2_report.md`](docs/week7_v2_report.md), [`src/ai_service_v2.py`](src/ai_service_v2.py), [`src/retriever.py`](src/retriever.py), [`notebooks/week7_ai_enhancement.ipynb`](notebooks/week7_ai_enhancement.ipynb), [`config/week7_v2_bundle.json`](config/week7_v2_bundle.json) |
| M9 | Chatbot: grounded answers, citations, insufficient-evidence / out-of-scope handling, UI | 🟡 Answers, citations and handling done in V2; UI remaining | `src/ai_service_v2.py` |
| M10 | Repeatable index updates (NFR4, 3 timed trials): 43 to 45 s each, target 15 minutes | ✅ Done | [`evaluation/week8_update_trials.csv`](evaluation/week8_update_trials.csv) |
| M11 | Build and source-verify full test sets (40 / 20 / 10 / 10), plus 10 learner-wording questions | ✅ Done | [`evaluation/week8_cases.json`](evaluation/week8_cases.json), [`evaluation/week8_reference_answers.json`](evaluation/week8_reference_answers.json) |
| M12 | **Topic 8: System Evaluation**. 33/40 correct, Hit@5 37/40, 90th-percentile time 1.29 s, 20/20 and 10/10 control questions. Not met: clarity 26/40, date caution 6/10. Status: provisional | ✅ Done | [`docs/week8_system_evaluation_report.md`](docs/week8_system_evaluation_report.md), [`notebooks/week8_system_evaluation.ipynb`](notebooks/week8_system_evaluation.ipynb), [`evaluation/week8_evaluation_results.csv`](evaluation/week8_evaluation_results.csv) |
| M13 | Rerun the Week 3 pipeline on the original PDFs | ✅ Done: byte-identical output, 711 chunks (Linux run; Colab not repeated) | [`docs/week4_evidence/week3_pipeline_rerun.json`](docs/week4_evidence/week3_pipeline_rerun.json) |

## Open issues
- **Chunk count:** settled at **711** (SRC-01 380, SRC-02 331) by rerunning the pipeline. The Week 3 write-up and proposal quote 663 from an earlier run.
- **Non-content chunks:** 276 of 711 chunks (256 found automatically, 20 by hand) are reference lists or back matter. They are listed in `config/approved_evidence_v1.json` and blocked as evidence and kept out of the Topic 7 index (Topic 4 condition P1).
- **Tables:** numeric tables are flattened in extraction. The service adds a warning when an answer uses one; V2 covers 25 such chunks (Topic 4 P2).
- **Incomplete evidence:** E04 and some new questions (Q03, Q21, Q23, Q24, Q40) are answered incompletely, because the search finds only part of the text needed. Give the model one chunk before and two or three after each good match.
- **Clarity (FR5):** 26/40 answers are clear enough for beginners, target 32. Ask the model to explain technical terms.
- **Date caution (RAI3):** 6/10, target 10. Four answers call older facts "current" or "currently".
- **Misread scale:** Q33 explains the balance score the wrong way round, although the right passage was found.
- **Response time:** the 90th percentile is 1.29 s (NFR1 met), but 3 of 40 answers took 12 to 28 s because the free Gemini API was busy.
- **AOI/AXI:** neither source covers them. These questions get the insufficient-evidence answer.

## Log
| Date | Update |
|---|---|
| 2026-11-17 | Topic 1 docs committed |
| 2026-11-18 | Topic 2 requirements/architecture and Topic 3 pipeline committed |
| 2026-12-13 | Progress tracker created; README brought up to date |
| 2026-12-13 | Topic 4 Data Quality & Bias Report: GO WITH CONDITIONS |
| 2026-12-13 | Topic 5: candidates, hard filters, 10-item evaluation and notebook prepared |
| 2026-12-13 | Topic 5: Colab run (30/30 calls); MSDR v1.0 selects `gemini-3.1-flash-lite` |
| 2026-12-13 | PR #1 (Topics 4–5) merged to `main`; README progress table added |
| 2026-12-13 | Week 3 pipeline rerun on the PDFs (identical output); all 711 chunks checked against their PDF pages |
| 2026-12-13 | Processed data committed; README kept in the original layout with Weeks 1–5 marked completed |
| 2026-12-14 | Week 4 report updated with the PDF checks; Weeks 1–5 complete on `main` |
| 2027-01-01 | Topic 6: AI service, three prompt versions, guardrails, tests and Colab notebook prepared |
| 2027-01-01 | Topic 6: Colab run (30 comparison runs, 8 security cases, 18 integrated runs); V3 selected; Week 6 completed |
| 2027-01-02 | Topic 7: document search, AI service V2, prompt V4, tests and Colab notebook prepared |
| 2027-01-02 | Topic 7: Colab run (9 functional tests, 20 evaluation runs, 8 security cases); E01 passes, E04 missed; Week 7 completed |
| 2027-01-02 | Topic 8: 90 new questions, reference answers, evaluation code, update trials and Colab notebook prepared |
| 2027-01-02 | Topic 8: Colab run (90 new questions, 27 regression cases, 3 update trials); V2 provisional; Week 8 completed |
