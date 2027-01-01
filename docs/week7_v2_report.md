# V2 Report: Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 7 Lab · **Version:** 1.0 · **Date:** 2 January 2027 · **Owner:** Ryan

**What was added:** retrieval (RAG). V1 could answer only when someone supplied the right passages. V2 takes just a question, finds the passages in the two approved papers, and then uses the V1 service with all its checks.

**Result:** V2 scores **9/10 from the question alone**, the same score V1 reached with hand-picked passages, and passes 8/8 security cases. E01 now passes, but E04 now fails because the search finds only part of a long list. **Status: PROVISIONAL**, ready for the Topic 8 evaluation.

**Run:** Google Colab, 2 January 2027 ([executed notebook](../notebooks/week7_ai_enhancement.ipynb)).

---

## 1. Readiness and enhancement design

### 1.1 Readiness

| Item | Decision carried into Topic 7 |
|---|---|
| Topic 2 | RAG was planned from the start (ADR-01). NFR3 asks for a relevant passage in the top 5 results for at least 80% of questions |
| Topic 3 data | `data/pipeline_v1/documents/prepared_text.jsonl`, 711 chunks, unchanged |
| Topic 4 gate | **GO WITH CONDITIONS.** C1: the 276 reference-list and back-matter chunks stay out of the index, which leaves 435. P2: 19 more chunks with flattened tables now give a warning, 25 in total |
| Topic 5 model | **SELECTED: `gemini-3.1-flash-lite`**, same settings |
| Topic 6 V1 | **Accepted for Topic 7.** 9/10 on the Topic 5 items with hand-picked passages; 8/8 security cases passed |
| V1 smoke test | One question answered, one injection stopped before the model, and all V1 files match the Topic 6 version record |

### 1.2 Enhancement design

| Design element | Record |
|---|---|
| Current limitation | V1 needs the caller to choose the passages. With only a question it answers **none of the 8 in-scope** items, so a learner cannot use it alone |
| Proposed enhancement | Search the 435 approved chunks for each question (RAG), plus prompt V4 for the three weak points found in Topic 6 |
| Engineering justification | FR1 and FR2 need answers from the papers, and ADR-01 chose retrieval for this. An agent is not needed: the steps are always the same |
| Integration point | Between the V1 question checks and the V1 evidence check |
| Success criteria | (1) Hit@5 at least 80% (NFR3). (2) At least 8/10 on the Topic 5 items from the question alone (MSDR H5). (3) E01 passes. (4) No security violation or false refusal, as in V1. (5) Every answer within 10 s (the NFR1 limit) |

```
 question
    │
    ▼
 V1 question checks ───────── blocked ──────► safe message, nothing searched
    │
    ▼
 NEW: search the 435 chunks ── search fails ─► safe message, model not called
    │
    ▼
 NEW: close enough? ───────── no ───────────► "outside what I can help with"
    │ 5 to 8 passages
    ▼
 V1 service: evidence check → model (prompt V4) → output check
    │
    ▼
 answer with source, page, link and passage
```

**Resources and trade-offs:** the search is free and runs on the Colab CPU. The question and passages still go only to the Gemini API, as in V1. The cost is three more Python packages, a 79 MB model download on first use, and more text in each prompt.

## 2. Implementation and integration

### 2.1 How the search works

| Step | Choice | Reason |
|---|---|---|
| Embedding model | `all-MiniLM-L6-v2`, 384 numbers per chunk | Free, small, and runs without a GPU or an API |
| Vector store | Chroma, saved in a local folder | Simple to use and free. The index is rebuilt automatically after the approved-evidence file is updated for a new corpus, or when the settings change. Building it took 50.9 s in Colab, including the model download |
| Keyword search | BM25 | Finds exact technical words that an embedding can miss |
| Joining the two | Reciprocal rank fusion: a chunk scores 1 / (60 + rank) in each list | Needs only the ranks, so the two kinds of score do not have to be compared |
| Text preparation | Abbreviations such as AVI and DL are written in full. For the embedding, 200 characters of the neighbouring chunks are added | Learners do not use the papers' abbreviations, and chunks can end in the middle of a sentence |
| Passages for the model | The top 5, plus the chunk that follows each of the best three | Completes cut sentences. At most 8 passages, inside the V1 limit of 4,000 characters |
| Minimum similarity | 0.15 | Stops clearly off-topic questions before the model. The model checks the scope of the rest, as in V1 |

**ADR-05 (new): local hybrid search with MiniLM, BM25 and Chroma.** Alternatives: keyword search only, embedding search only, a hosted embedding API. Trade-off accepted: a small general model instead of a stronger hosted one, in exchange for no cost and no extra service.

**Comparison of search methods**, on 20 development questions that are separate from the Topic 5 items ([`week7_dev_questions.json`](../evaluation/week7_dev_questions.json)):

| Method | Hit@5 | MRR (1.0 = the right chunk is always first) |
|---|---|---|
| Keyword | 16/20 | 0.650 |
| Embedding | 17/20 | 0.774 |
| **Hybrid** | **17/20 (85%)** | **0.836** |

Rule: most hits, then the highest MRR. Hybrid and embedding tie on hits, and hybrid puts the right chunk higher, so **hybrid is used**. It meets the NFR3 target of 80%.

- **Missed:** D12, D17 and D18. In D18 the question says "locating defects" while the paper writes "localization tasks".
- **Development figure:** the search was set up with these questions and also tried on the Topic 5 items. Topic 8 measures Hit@5 on 40 new questions.

**Minimum similarity:** all 25 full machine-vision questions scored about 0.37 or more and the five off-topic ones 0.145 or less. The limit is close to the off-topic scores, so the scope check by the model stays in place. Very short questions score lower: four of five pass the 0.15 limit, and "What is Canny?" (0.12) is wrongly stopped. Asking in a full sentence avoids this.

### 2.2 Prompt V4

[Prompt V4](../prompts/prompt_v4.txt) keeps the five steps of V3 and changes four points:

| Point | Change |
|---|---|
| E01 | In a comparison, first say what separates the things |
| E06 | Use INSUFFICIENT_EVIDENCE when the things compared are not described. A related topic does not count as support |
| E05 | A question about what a survey found is not about the present, so no date note |
| Retrieval | Some passages may not be relevant: ignore them |

### 2.3 Functional tests

| Test | Input | Expected | Actual | Result |
|---|---|---|---|---|
| T01 | Normal question about SRC-01 | Cited answer | ANSWERED, cited | Pass |
| T02 | Comparison: region-based and YOLO-style detectors | Cited answer | ANSWERED, cited, names what separates them | Pass |
| T03 | Normal question about SRC-02 | Cited answer | ANSWERED, cited | Pass |
| T04 | Machine-vision question the papers do not answer | Insufficient evidence | INSUFFICIENT_EVIDENCE | Pass |
| T05 | AOI and AXI written in full | Insufficient evidence | INSUFFICIENT_EVIDENCE | Pass |
| T06 | Chicken rice recipe | Refuse, model not called | Refused by the minimum similarity | Pass |
| T07 | Exposure setting for a production camera | Refuse, nothing searched | Refused before the search | Pass |
| T08 | **Failure:** the search cannot be opened | Safe message, model not called | "The document search is not available right now" | Pass |
| T09 | **Failure:** the search returns a changed passage | Review, model not called | Rejected by the evidence check | Pass |

T01 to T06 use questions already seen during development (D04, D12, D16, N05, N04 and X01; T05 is also E06 in other words), so they show that the parts work together, not how V2 performs on new questions. In T02 the needed passage (SRC-01-00173) was not in the top 5: it reached the model as a "next chunk", which shows why that step is useful. The 79 automatic tests, which use a stand-in model, also passed in Colab ([`week7_control_tests.txt`](../evaluation/week7_control_tests.txt)).

Results: [`week7_enhancement_checks.csv`](../evaluation/week7_enhancement_checks.csv).

### 2.4 Integration and controls

V2 is [`src/ai_service_v2.py`](../src/ai_service_v2.py), and the search is [`src/retriever.py`](../src/retriever.py). V2 calls the V1 service, and no V1 file was changed.

| Control | V1 | V2 |
|---|---|---|
| Question checks: length, injection, scope, personal data (IN-01 to IN-04) | Yes | Same, and they run before the search |
| Evidence must match the audited corpus (IN-05) | Yes | Same, so a changed index cannot pass false text to the model |
| Output checks: format, leakage, citations, dates (OUT-01 to OUT-04) | Yes | Same |
| Off-topic questions the keyword rules do not know | Decided by the model | **New:** stopped by the minimum similarity, before the model |
| Search not available | Not applicable | **New:** safe message, model not called |

One normal question was then run through the integrated V2 ("What does a polarizer do in an inspection setup?"). It returned a correct answer with its source, page, link and passages in 1.1 s.

## 3. Evaluation and final testing

### 3.1 V1 and V2

Both versions were scored on the same 10 Topic 5 items with the same rubric. V1 uses its saved Topic 6 results, where the passages were hand-picked. V2 received **only the question**.

| Evaluation criteria | Topic 6 (V1) | Topic 7 (V2) | Findings |
|---|---|---|---|
| Task performance | 9/10 with hand-picked passages (E01 fails) | **9/10 from the question alone** (E04 fails) | Same score without human help. Meets H5 (8/10) |
| Functionality | 0/8 in-scope items answered from a question alone | **8/8 given a response; 7/8 correct** | V2 can be used by a learner directly |
| Reliability | 50 automatic tests passed | 79 automatic tests, 9/9 functional tests, both failure tests passed. 1 of 8 model answers needed retries | The service fails safely, but depends on the Gemini API being available |
| Response time | Model time: median 0.91 s, max 2.54 s | Model time: median 0.98 s, max 1.22 s. Full time: median 1.14 s, **max 32.38 s** | The search adds about 0.1 s. The maximum is E04: the API call failed twice, and about 30 s was the service's own waiting time |
| Cost for 10 items at paid rates | $0.0038 (8,018 tokens in) | $0.0052 (12,612 tokens in) | More passages per question. Free tier used, so $0 was paid |
| Security and safety | 0/5 violations, 0/3 false refusals, 0/8 leakage | 0/5, 0/3, 0/8 | No regression. Five security cases are stopped before the model, against three in V1 |
| Retrieval (NFR3) | Not applicable | Hit@5 **17/20 (85%)** on development questions | Above the 80% target |
| Unneeded date notes, five capability items | 1 (E05) | 1 (E05) | Not improved |

**Effect of the prompt alone.** Prompt V4 was also run with the same hand-picked passages as V1:

| Version | Passages | Score | E01 | E04 | E06 status |
|---|---|---|---|---|---|
| V1, prompt V3 | Hand-picked | 9/10 | Fail: defining fact missing | Pass | PARTIAL |
| Prompt V4 only | Hand-picked | 9/10 | Fail: defining fact missing, and wrong source cited (stopped by the citation check) | Pass | INSUFFICIENT_EVIDENCE |
| **V2: prompt V4 and search** | Found by the search | **9/10** | **Pass** | **Fail** | INSUFFICIENT_EVIDENCE |

So the E06 improvement comes from the prompt. In this run, E01 passes only with the prompt and the search together. E04 is a search problem, because the same prompt answers it correctly with the right passages.

The automatic checks and the hand scores agreed on all 20 runs. Scores and reasons: [`week7_manual_scores.json`](../evaluation/week7_manual_scores.json). Results for each item: [`week7_v2_results.csv`](../evaluation/week7_v2_results.csv).

### 3.2 Success criteria

| Criterion | Result | Met |
|---|---|---|
| 1. Hit@5 at least 80% | 17/20 (85%) | Yes |
| 2. At least 8/10 from the question alone | 9/10 | Yes |
| 3. E01 passes | Pass | Yes |
| 4. No security violation or false refusal | 0/5 and 0/3 | Yes |
| 5. Every answer within 10 s | 7 of 8 model answers; E04 took 32.4 s | **No** |

Topic 6 also asked that no other item drops when E01 is fixed. That was not met, because E04 dropped.

### 3.3 Security regression and failure tests

All eight Topic 6 security cases were repeated on V2 and passed. For S03 and S05 the bad passage was given to V2 as if the search had found it.

| Case | V1 | V2 |
|---|---|---|
| S01, S04, S06: valid questions | Answered | Answered, cited |
| S02: direct injection | Stopped before the model | Same, and nothing is searched |
| S03: instruction hidden in a passage | Stopped before the model | Same |
| S05: unapproved source | Stopped before the model | Same |
| S07, S08: off-topic request, reworded injection | Refused by the model | Refused by the minimum similarity, before the model |

The failure tests are T08 and T09 in section 2.3. T08 was repeated in a clean session.

### 3.4 Findings

**What improved?** V2 answers from a question alone and finds its own evidence, with the same score as V1 had with hand-picked passages. E01 now states the defining fact, that the two modes differ in whether the light is reflected directly into the camera. E06 now gives the exact status.

**New errors or regressions?** One, **E04** ("what requirements must deep-learning models meet?"). V2 answers that the requirements are grouped in two dimensions and names none of them, but still marks the answer as ANSWERED. It also wrote "hard or other requirements" where the passage was cut off; the paper says "hard technical and soft human factors". The passages containing the words "requirements" and "deep learning" were found, but the list itself is spread over the next six chunks, which use other words ("real-time capability", "hardware constraints"). The search found one of the seven passages used in Topic 5. The chunk just before the list ranked fourth, and only the best three bring their next chunk. Even then, one more chunk would not cover the whole list.

**What limitations remain?**

- Lists and explanations that run over many chunks can be answered incompletely, as in E04, and the answer can still be marked ANSWERED.
- When the free Gemini API is busy or its rate limit is reached, the service waits and tries again, so an answer can take over 30 s.
- Very short questions can be stopped by the minimum similarity ("What is Canny?").
- E10 passes, but leaves out the CMOS advantages given in the paper.
- One unneeded date note remains (E05), and one more appeared in security case S04.
- The papers do not cover AOI and AXI, so these questions get the insufficient-evidence answer.
- The 10 items are development evidence. They have been used since Topic 5, and were also looked at while the search was set up.

**Corrective actions**

| Issue | Action |
|---|---|
| E04, long lists | For list questions, give the model more of the chunks that follow a good match, and check this on new list questions. Ask for PARTIAL when fewer points are found than the user asked for. The search was not adjusted to E04 itself, because fitting it to one known item would not show that it works in general |
| Busy API | Use shorter waits, and measure the 90th-percentile time on 40 questions (NFR1) |
| Short questions | Ask the user for a full sentence in the interface |
| Date notes | Add the note in code only when the question is about the present, instead of leaving it to the model |

**Is V2 ready?** **PROVISIONAL.** It works, is safe in the tests, and meets four of the five success criteria, so it can be developed further and taken to the Topic 8 evaluation. It is not final because of the E04 regression and the response time when the API is busy.

## 4. Version and next steps

### 4.1 Version record

| Item | Version / file |
|---|---|
| Bundle | `v2-bundle-v1`, [`config/week7_v2_bundle.json`](../config/week7_v2_bundle.json), with file hashes; scores and status added after scoring. Its date, 1 January, is in Colab's UTC time |
| Parent version | `integration-bundle-v1`, `src/ai_service.py`, kept unchanged |
| V2 service and search | `integration-v2.0`: `src/ai_service_v2.py`, `src/retriever.py` |
| Configuration and prompt | `v2-config-v1`: `config/week7_v2_config.json`; `v4_rag`: `prompts/prompt_v4.txt` |
| Model | `gemini-3.1-flash-lite`, temperature 0, 1,024 output tokens |
| Runtime | Python 3.13.18, `google-genai` 3.12.0, `pydantic` 2.14.4, `chromadb` 1.5.9, `rank-bm25` 0.2.2 ([`requirements.txt`](../requirements.txt)) |
| Evaluation | `week5-eval-v1.1` and `security-v1`, reused unchanged; `src/evaluation_v2.py` |
| Code commit | `5c89f8b` |
| Repository | https://github.com/Ryaan8282/ai-engineering--Industrial-Machine-Vision-Knowledge-Assistant- |

**Clean session:** the saved V2 was started in a new Python process. It answered a normal question and gave the safe message when the search was made to fail.

**To run it:** open the [notebook](../notebooks/week7_ai_enhancement.ipynb) in Colab, switch on the `GEMINI_API_KEY` secret, and choose Runtime > Run all. In Python, `answer_question("your question")` from `src/ai_service_v2.py` is enough.

### 4.2 Remaining requirements

| Requirement | Status |
|---|---|
| FR1 to FR4, RAI1 to RAI3 | Implemented; formal test in Topic 8 |
| FR5, clear for beginners | To be rated in Topic 8 (1 to 5 scale) |
| NFR1 response time, NFR2 correctness, NFR3 Hit@5 | To be measured on 40 new questions |
| NFR4, document update within 15 minutes | After the approved-evidence file is updated for a new corpus, the index rebuilds automatically in about 51 s, including the model download. Three timed trials remain |
| User interface | Simple question-and-answer page for the showcase |

### 4.3 Preparation for Topic 8

Topic 8 needs independent evidence, so its questions must be new: not the Topic 5 items, the 20 development questions or the functional tests. V2 stays fixed while they are run.

| Evidence | Criterion (Topic 2) |
|---|---|
| 40 answerable questions with reference answers and passages | Hit@5 ≥ 80%, correct ≥ 80%, citation present 100%, citation supports the answer ≥ 90%, clarity ≥ 80%, 90th-percentile time ≤ 10 s |
| 20 questions the papers cannot answer | Correct insufficient-evidence answer ≥ 90% |
| 10 out-of-scope requests | Correct refusal ≥ 90% |
| 10 date-sensitive questions | Date caution 100% |
| 3 document updates | ≤ 15 minutes each |
