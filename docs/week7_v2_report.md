# V2 Report: Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 7 Lab · **Version:** 1.0 · **Date:** 2 January 2027 · **Owner:** Ryan

**What was added:** retrieval (RAG). V1 could answer only when someone supplied the right passages. V2 takes just a question, finds the passages in the two approved papers, and then uses the V1 service with all its checks.

**Result:** @@RESULT@@

**Run:** Google Colab, @@RUN@@ ([executed notebook](../notebooks/week7_ai_enhancement.ipynb)).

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
| Vector store | Chroma, saved in a local folder | Simple to use and free. The index is rebuilt automatically if the corpus or the settings change, which took @@BUILD@@ s |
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

**Minimum similarity:** all 25 full machine-vision questions scored 0.37 or more and the five off-topic ones 0.145 or less. Very short questions score lower: four of five pass the 0.15 limit, and "What is Canny?" (0.12) is wrongly stopped. Asking in a full sentence avoids this.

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
@@FUNC@@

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

@@REST@@
