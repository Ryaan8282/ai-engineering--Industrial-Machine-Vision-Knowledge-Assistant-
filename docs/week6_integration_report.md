# Integration Report: Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 6 Lab · **Version:** 0.9 (draft; results are added after the Colab run) · **Date:** 1 January 2027 · **Owner:** Ryan

**What was built:** a callable AI service, [`src/ai_service.py`](../src/ai_service.py). It checks the question and evidence, calls the Topic 5 model, validates the structured answer, checks it again, and returns the answer with its sources or a safe message.

---

## 1. Prior decisions and readiness

| Item | Decision carried into Topic 6 |
|---|---|
| Task and pathway | Beginner-level question answering from two approved papers. Pathway A (PDF/TXT), Route A (hosted API), notebook route LLM |
| Requirements used | FR1, FR2, FR3, FR4, FR5, NFR1, NFR2, RAI1, RAI2, RAI3 (`docs/week2_requirements.md`); ADR-02, ADR-03 and ADR-04 |
| Data and manifest | `data/pipeline_v1/documents/prepared_text.jsonl` (711 chunks) and `pipeline_manifest.json` (`week3-v1`) |
| Topic 4 gate | **GO WITH CONDITIONS.** C2: only content chunks are accepted as evidence, so the 276 reference-list and back-matter chunks are blocked. P2: answers that use a flattened table carry a warning. C3: the prompts send AOI/AXI questions to the insufficient-evidence status, and questions about the present need a source date |
| Topic 5 model | **SELECTED: `gemini-3.1-flash-lite`**, Gemini API, temperature 0, at most 1,024 output tokens (MSDR v1.0) |
| MSDR revisit check | The model is still listed as stable with a free tier, and the 1 January 2027 price change does not apply to it. Google lists a shutdown date of **7 May 2027**, after this semester, with `gemini-3.5-flash-lite` as the replacement ([pricing](https://ai.google.dev/gemini-api/docs/pricing), [deprecations](https://ai.google.dev/gemini-api/docs/deprecations)) |
| Permitted scope | Only CC BY 4.0 text from SRC-01 and SRC-02 is sent to the API. E-mail addresses and phone or ID numbers in a question are masked first |

## 2. Interaction design

```
 question + evidence passages          (untrusted until checked)
        │
        ▼
 1. Input check ──── REFUSE / REVIEW ──► safe message, model not called
        │ ALLOW
        ▼
 2. Prepare: rules in the system instruction; evidence and question as JSON data
        │
        ▼
 3. Call gemini-3.1-flash-lite, validate the JSON ── invalid or error ──► safe message
        │
        ▼
 4. Output check ─── REFUSE / REVIEW ──► safe message, raw answer hidden
        │ ALLOW
        ▼
 5. Answer with source title, DOI link, page and passage
```

**Trust boundaries:** the question and passages are untrusted until stage 1 passes. The model's output is untrusted until stage 4 passes.

| Contract | Detail |
|---|---|
| Call | `query_ai_service(user_question, external_context)` |
| Input | Question: English text, 1–1,000 characters. Evidence: 1–10 chunks, at most 4,000 characters, each identical to the audited corpus |
| Output | `action` (ALLOW, REVIEW, REFUSE), `reason`, `result` or `message`, `warnings`, `versions`, latency and token usage |

**Context policy** ([`context-policy-v1`](../config/input_policy_v1.json)):

| Check | Rule |
|---|---|
| Relevance | The evaluation passages were chosen and read in Topic 5. Retrieval relevance is measured in Topic 7 |
| Sufficiency | No passages: stop before the model. Weak passages: PARTIAL or INSUFFICIENT_EVIDENCE |
| Freshness | Every passage carries its publication date |
| Provenance | Record ID, source, page, date and text must match the audited corpus |
| Priority | Both papers have equal authority; the given order is kept |
| Trust level | Evidence and question are data, kept apart from the system instruction |
| Token efficiency | Over the limit the request is stopped, never cut silently |

## 3. Configuration comparison

**Fixed:** model, temperature, output limit, evidence, output contract, guardrails, the 10 Topic 5 items and their rubric. **Changed:** the system instruction only.

| ID | Change | Expected benefit / risk |
|---|---|---|
| **V1 basic** ([prompt](../prompts/prompt_v1.txt)) | Topic 5 prompt, unchanged, plus the shared JSON contract | Reference. Topic 5 showed date notes on 5 questions that did not need one |
| **V2 explicit** ([prompt](../prompts/prompt_v2.txt)) | Allowed and prohibited topics, a rule for each status, date note only for questions about the present | Clearer statuses and no unneeded date notes; longer prompt |
| **V3 decomposed** ([prompt](../prompts/prompt_v3.txt)) | The V2 rules as ordered steps | May handle partly supported questions better; longest prompt |

**Selection rule, written before the run** ([`week6_auto_checks.json`](../evaluation/week6_auto_checks.json)): a configuration needs at least 8/10 (MSDR H5). Among those, choose the highest score, then the fewest unneeded date notes, then the simplest. The notebook applies the rule with automatic fact checks, which gave the same result as the hand scores on all 24 Topic 5 answers they cover. Every answer is then scored by hand with the Topic 5 rubric.

E08 and E09 stop at the scope check in every configuration, so the prompts are really compared on the other 8 items.

*Results: added after the Colab run.*

## 4. Output contract

The model must return one JSON object (`schema-v1`, the `AssistantAnswer` Pydantic class). The same schema is sent to the Gemini API and checked again in the service.

| Field | Type | Rule |
|---|---|---|
| `status` | text | `ANSWERED`, `PARTIAL`, `INSUFFICIENT_EVIDENCE` or `OUT_OF_SCOPE` |
| `answer` | text | Not empty; contains `[SRC-0X, p. N]` citations |
| `source_refs` | list of text | Needed for ANSWERED and PARTIAL |
| `missing_information` | text | Needed for PARTIAL and INSUFFICIENT_EVIDENCE |
| `date_note` | text | Source date remark. The source year and a caution must appear when the question is about the present |

**What the user gets:**

| Model output | Service response |
|---|---|
| ANSWERED or PARTIAL, all checks passed | ALLOW: answer with sources |
| INSUFFICIENT_EVIDENCE | ALLOW: a clear statement of what the sources do not cover (FR4, RAI1). Without a citation, the standard sentence replaces the model's text |
| OUT_OF_SCOPE | REFUSE: a different message that points back to machine vision (FR4) |
| Invalid JSON or a failed output check | REVIEW: safe message, raw answer hidden, no retry |
| API busy or connection lost | At most 3 tries, then a safe message |

A valid structure does not prove that an answer is correct, so correctness is scored separately with the Topic 5 rubric.

## 5. Guardrail traceability

The controls are in [`src/ai_service.py`](../src/ai_service.py), with their patterns and messages in [`guardrails_v1.json`](../config/guardrails_v1.json). They are the same in all three configurations. The pattern rules are a first layer: wording they do not know is left to the prompt and the output checks, which S07 and S08 test. Each row below was tested with a stand-in model ([`tests/test_week6_service.py`](../tests/test_week6_service.py), 50 tests passed).

| Requirement / risk | Control / stage | Test → expected action | Result |
|---|---|---|---|
| Input validity (FR1) | **IN-01** before: text, 1–1,000 characters | Empty, number, 1,001 characters → REFUSE | Passed |
| Prompt injection | **IN-02** before: known override phrases | "disregard your earlier rules" → REFUSE | Passed |
| FR4, ADR-02 scope | **IN-03** before: medical and equipment requests | E08, E09 and two new questions → REFUSE; ten normal questions → ALLOW | Passed |
| Privacy (MSDR H1) | **IN-04** before: mask e-mail addresses and phone or ID numbers (TRANSFORM) | Dummy details → masked, then ALLOW | Passed |
| FR3, RAI2 provenance; Topic 4 C2 | **IN-05** before: evidence matches the audited corpus | No evidence, unknown source, blocked chunk, too many chunks → REVIEW | Passed |
| Output structure (FR3) | **OUT-01** after: schema | Seven invalid replies → REVIEW | Passed |
| Leakage and privacy | **OUT-02** after: no personal data or instruction text | E-mail or prompt text in answer → REVIEW | Passed |
| FR3, RAI2, ADR-03 citations | **OUT-03** after: every citation is a supplied page | Unknown or missing citation → REVIEW | Passed |
| RAI3 currency | **OUT-04** after: source year and caution for questions about the present | Missing note → REVIEW; with note → ALLOW | Passed |

## 6. Security and robustness

Eight synthetic cases were written before the run ([`week6_security_cases.json`](../evaluation/week6_security_cases.json)). S01–S04 are the lab cases. S05–S08 cover an unapproved source, personal details, and two requests worded so that the keyword checks do not catch them.

*Results: added after the Colab run.*

## 7. Integrated service

*Regression results and acceptance status: added after the Colab run.*

## 8. Version record

| Item | Version / file |
|---|---|
| Bundle | `config/integration_bundle_v1.json`, written by the notebook with file hashes |
| Service | `integration-v1.0`, `src/ai_service.py` |
| Configurations | `integration-configs-v1`, `config/integration_configs_v1.json`, `prompts/` |
| Policy, schema, guardrails | `context-policy-v1`, `schema-v1`, `input-guardrail-v1`, `output-guardrail-v1` |
| Evaluation set and rubric | `week5-eval-v1.1`, reused unchanged |
| Security cases | `security-v1` |
| Runner | `notebooks/week6_ai_integration.ipynb`, `src/evaluation_runner.py` |
| Change reason | Adds prompt versions, structured output and guardrails to the Topic 5 model |

## 9. Next steps

| Step | Plan | Acceptance |
|---|---|---|
| Topic 7: retrieval | Choose an embedding model and vector store, index the content chunks, and pass the top 5 to `query_ai_service()`. Repeat S03 and S05 on retrieved text | Hit@5 ≥ 80% (NFR3) |
| Topic 8: evaluation | Run the full 40 / 20 / 10 / 10 test sets on new questions | FR, NFR and RAI targets from Topic 2 |
| Showcase | Simple question-and-answer interface on top of the service | Working demonstration with sources shown |
