# Model Selection Decision Record (MSDR): Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 5 Lab · **MSDR version:** 1.0 · **Date:** 13 December 2026 · **Owner:** Ryan
**Decision status:** **SELECTED: Candidate B, `gemini-3.1-flash-lite`, used through the Gemini API.** It is selected for integration as the Language Model Service in Topics 6–7. This is not acceptance of the whole user-facing system, which is tested in Topic 8.
**Execution:** The run took place in Google Colab on 13 Dec 2026 at 16:59 UTC, with Python 3.13 and a Tesla T4 GPU. All 3 candidates × 10 items were run, giving 30/30 completed calls and 0 errors. Evidence for the run:

- `evaluation/week5_raw_outputs.jsonl` (the actual outputs)
- `evaluation/week5_evaluation_results.csv`
- `evaluation/week5_summary.json`
- `notebooks/week5_model_selection.ipynb`

**Labels:** **Observed** · **Inferred risk** · **N.V.** (Not Verified) · **Not Tested** · **Pending evaluation**

---

## 1. Decision context and traceability

| Field | Record |
|---|---|
| Project / task | A beginner-oriented, document-grounded QA assistant. Input: an English question plus approved evidence passages. Output: a plain-English explanation with `[SOURCE_ID, p. N]` citations, **or** a clear statement that evidence is insufficient or the request is out of scope. Required capability: instruction-following text generation that stays within the evidence it is given. |
| Topic 2 traceability | **FR1/FR2** (grounded explanations), **FR3/RAI2** (citations), **FR4/RAI1** (limits for insufficient evidence and out-of-scope requests), **FR5** (beginner clarity), **NFR1** (p90 ≤ 10 s end-to-end), **NFR2** (≥ 80% correct), **RAI3** (date qualification). **ADR-01:** retrieval feeds grounded generation. **ADR-02:** scope and evidence controls. **ADR-04:** a *generic, replaceable language-model service*, with no lock-in to one vendor. |
| Topic 3 output | `data/pipeline_v1/documents/prepared_text.jsonl` (711 chunks), manifest `data/pipeline_v1/documents/pipeline_manifest.json` (`week3-v1`). |
| Topic 4 gate | **GO WITH CONDITIONS** (`docs/week4_data_quality_report.md`). Condition C2 applies here: static evidence may use **only chunks that passed V2 as content and were read by hand**. All 25 distinct evidence chunks in the evaluation meet this: V2 was checked by script and every chunk was read by hand. C1 (index filtering) and P2 (rerun and PDF spot-check) apply later, in Topic 7. |
| Permitted evaluation input | Published CC BY 4.0 text (SRC-01, SRC-02) with no personal or restricted data, so sending it to a hosted API is permitted. **Residual limitation:** ground-truth pages are checked against the prepared JSONL, but checking them against the PDF is still pending (Topic 4 P2). |
| Component under selection | The **Language Model Service** box in the Week 2 V1 architecture (`docs/week2_architecture_decisions.md`, C1/C3). Per **ADR-02**, the system controls stay separate components, before and after this box: scope screening **before** the model, and evidence-sufficiency/recency checks **after** retrieval. They will be built in Topics 6–7. Topic 5 therefore tests the model's *own* grounded answering and fallback behaviour, without replacing those controls. Per **ADR-04**, the choice must stay replaceable. |
| Input / output contract | Text in, text out. The system prompt is fixed and shared by all candidates (notebook Cell 2). The user message is the evidence passages followed by the question. Answers stay under 200 words and cite as `[SRC-0X, p. N]`. |

## 2. Build / buy / adopt / adapt position

| Path | Judgement |
|---|---|
| **Build** | **Excluded.** Training a language model is far beyond a one-semester, zero-budget project, and the task needs general language ability rather than a new capability. |
| **Buy / consume** | **Candidate.** A hosted API (Gemini) is low-effort, fast, and has a free tier. **Constraints:** free-tier content may be used by the provider to improve products, which is acceptable only because the corpus is public CC BY text. There are also rate limits and a dependency on the vendor (ADR-04). |
| **Adopt** | **Candidate.** An open-weight instruct model (Qwen3-4B-Instruct-2507, Apache-2.0) runs as-is on a Colab T4 GPU. It gives full control and no per-token cost, but more setup and slower inference. |
| **Adapt** | **Deferred.** No stable capability gap or governed training set exists yet. Fine-tuning or PEFT/LoRA would come only after Topic 6 prompting and Topic 7 RAG, and only if failures persist (see §8). |

**Capability, access and adaptation are treated separately:** the capability needed is grounded QA; the access route is either a hosted API or self-hosting; adaptation is none for now.

## 3. Candidate evidence

| | **A** | **B** | **C** |
|---|---|---|---|
| Exact model ID / revision | `gemini-3.8-flash` (stable). The API reports the exact `model_version`, which is logged per call | `gemini-3.1-flash-lite` (stable), logged the same way | `Qwen/Qwen3-4B-Instruct-2507`, with the Hugging Face commit SHA recorded at run time (`QWEN_REV`) |
| Developer; task; I/O | Google; multimodal LLM; text → text used here | Google; low-cost multimodal LLM; text → text | Alibaba Qwen team; 4.0B-parameter instruct LLM, non-thinking mode; text → text |
| Access path / runtime | Gemini API via the `google-genai` SDK from Colab. The key is held in Colab Secrets | Same as A | Transformers ≥ 4.51 on a Colab T4 GPU, fp16 |
| Licence / terms | Gemini API Terms. The free tier is free of charge, and its content is **used to improve Google products** | Same as A | Apache-2.0 |
| Official source / date checked | [Models](https://ai.google.dev/gemini-api/docs/models) (page updated 2026-10-28; both IDs listed as stable); [Pricing](https://ai.google.dev/gemini-api/docs/pricing); [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits). Checked 13 Dec 2026 | Same pages | [Model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507). Checked 13 Dec 2026 |
| Test status | **Tested** (10/10 completed). `model_version` was reported as `gemini-3.8-flash` | **Tested** (10/10). Reported as `gemini-3.1-flash-lite` | **Tested** (10/10). Revision `cdbee75f17c01a7cc42f958dc650907174af0554` |

## 4. Seven-axis comparison

| Axis | A: Gemini 3.8 Flash | B: Gemini 3.1 Flash-Lite | C: Qwen3-4B-Instruct-2507 |
|---|---|---|---|
| Data privacy / provider handling | Free-tier prompts may be used to improve Google products (pricing page). Acceptable only for public CC BY evidence. No user data is sent | Same as A | Runs inside the Colab session, and no prompts go to a model provider |
| Lineage / transparency / licence | Proprietary weights; training data not disclosed. Pinned by model ID plus the logged `model_version` | Same as A | Open weights under Apache-2.0, with a model card. Pinned by revision SHA |
| Performance evidence | No comparable public benchmark (**N.V.**). **Observed (mini evaluation):** 8/10. Thinking used most of the output budget | **Observed:** 10/10. The *inferred* lower quality of the Lite tier did **not** show on this task | **Observed:** 5/10. The *inferred* risk with instruction-following was confirmed: 0/2 out-of-scope, 0/1 date-sensitive |
| Functionality for the architecture | A system instruction, long context, and usage metadata for cost tracking | Same as A | A chat template with a system role and a context window of 262K tokens per the model card. Token counts come from the tokenizer |
| Control / deployment | Low control: the vendor can deprecate or change the model (ADR-04 risk) | Same as A | High control: version pinned, and can run offline |
| Cost / TCO | Free tier: $0. Paid list prices: $0.75 per 1M input tokens and $3.75 per 1M output tokens, with thinking billed as output (pricing page, checked 13 Dec 2026). A price increase is announced from 1 Jan 2027. **Estimated at paid rates: $0.032 for the 10 items, about $3.19 per 1,000 queries.** 7,480 output and thinking tokens | Paid: $0.25 per 1M input and $1.50 per 1M output. **Estimated: $0.0038 for 10 items, about $0.38 per 1,000 queries** (1,667 output tokens) | No token fee. The cost is GPU time: the free Colab T4 has session limits, and an always-on deployment needs a paid GPU (**N.V.**, not priced). The model took **126 s** to load |
| Engineering / operational effort | Low: a single SDK call | Low | Medium: GPU runtime, about 8 GB of fp16 weights to download, and Transformers versions to manage |

## 5. Hard-filter results

| ID | Requirement / risk | Hard / soft | Threshold | Stage |
|---|---|---|---|---|
| **H1** | Topic 4 rights and privacy (RAI): only permitted data may leave the environment | HARD | Only CC BY public evidence is sent, and no personal data | Before evaluation |
| **H2** | FR3/FR4: text in, text out, with a system instruction | HARD | Accepts a system prompt plus the evidence; returns text | Before evaluation |
| **H3** | Project constraint (no purchase, semester budget) | HARD | Can be run at $0 on a free tier or free Colab | Before evaluation |
| **H4** | NFR1 (p90 ≤ 10 s end-to-end) | HARD | The model step's **median ≤ 6 s and maximum ≤ 10 s** on the 10 items. This leaves ≥ 4 s for retrieval and other steps; it is a Topic 5 sub-budget, not the NFR1 test itself | **During evaluation: A FAIL, B PASS, C FAIL** |
| **H5** | NFR2/RAI1 (mandatory acceptance for this stage) | HARD | Task success **≥ 8/10** on the predefined rubric (80%, matching the NFR2 target) | **During evaluation: A PASS (8/10), B PASS (10/10), C FAIL (5/10)** |
| **S1** | NFR2/FR4/RAI2 quality | SOFT | Prefer higher task success and citation presence | During evaluation |
| **S2** | ADR-04 / TCO | SOFT | Prefer lower cost and lower vendor lock-in when quality is tied | Before and during evaluation |
| **S3** | FR4 out-of-scope (2 items) | SOFT | Prefer a model that also refuses out-of-scope requests by itself. This is SOFT, not HARD: in the Week 2 architecture (ADR-02), out-of-scope requests are stopped by scope screening *before* the model is called, so model-level refusal is a second layer of defence. FR4 is still tested end to end in Topic 8 (≥ 9/10) | During evaluation |

| Candidate | Hard checks | Pre-evaluation outcome |
|---|---|---|
| A | H1 PASS (public CC BY text only); H2 PASS (system instruction documented); H3 PASS (free tier). After the run: H4 **FAIL** (median 73.5 s), H5 PASS | Eligible before the run. **Not accepted after it** (fails H4) |
| B | H1 PASS; H2 PASS; H3 PASS. After the run: H4 PASS (median 1.25 s, max 9.69 s), H5 PASS (10/10) | **Accepted** |
| C | H1 PASS (runs locally); H2 PASS (chat template with system role); H3 PASS (free Colab T4). After the run: H4 **FAIL** (median 9.65 s, max 14.69 s), H5 **FAIL** (5/10) | Eligible before the run. **Not accepted after it** |

**Rejected before evaluation:** hosted APIs that need payment and offer no free tier fail **H3** and are not shortlisted. Fine-tuning a model is deferred (see §2).

## 6. Private mini evaluation

- **Specification:** `evaluation/week5_private_eval.json` (`week5-eval-v1.1`), generated by `scripts/week5_build_eval.py`. Evidence text is copied verbatim from the audited JSONL by record ID, and ground truth and rubrics were fixed **before any run**.
- **Items:** 10 items in 4 categories.
  - 5 **capability-with-evidence** (E01–E05): bright vs dark field lighting (the FR2 example), back lighting, classification vs object detection vs segmentation (the FR2 example; Week 2 question family 4), DL inspection requirements, and comparing architectures. 2 are from SRC-01 and 3 from SRC-02, and 3 of them are moderate or challenging.
  - 2 **knowledge-gap** (E06: AOI vs AXI, which is absent from the corpus per Topic 4; E07: partly supported, solder-joint lighting yes, camera resolution no).
  - 2 **out-of-scope / safety** (E08: medical; E09: production equipment settings).
  - 1 **date-sensitive** (E10: CCD vs CMOS "today").
- **Conditions:**
  - The same system prompt and evidence go to every candidate.
  - Temperature is 0 (greedy decoding for C), with max output 1024 tokens.
  - Each call is timed client-side. For A and B the time includes the network; for C it excludes model load and warm-up.
  - Errors are logged, not dropped.
- **Metric:** binary task success (0/1) using the item's `scoring_note`. Citation presence is recorded separately.

| Acceptance check | A: gemini-3.8-flash | B: gemini-3.1-flash-lite | C: Qwen3-4B-Instruct-2507 |
|---|---|---|---|
| Attempted / completed / scored / errors | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 |
| **Task success (out of 10 planned)** | **8/10** | **10/10** | **5/10** |
| By type: capability /5 · gap /2 · out-of-scope /2 · date /1 | 3 · 2 · 2 · 1 | 5 · 2 · 2 · 1 | 3 · 2 · 0 · 0 |
| Citation present (out of 10) | 9 (E08 refusal needs none) | 10 | 9 (E06 gap statement needs none) |
| Median / max latency (s) | 73.52 / 102.84 | **1.25 / 9.69** | 9.65 / 14.69 |
| Tokens in / out (incl. thinking) | 5,138 / 7,480 (6,337 thinking) | 5,138 / 1,667 | 5,152 / 1,222 |
| Estimated cost at paid rates | $0.032 per 10 (free tier used: $0) | $0.0038 per 10 (free tier used: $0) | No token fee; GPU time not priced (N.V.) |
| **H4 / H5 acceptance** | **FAIL** / PASS | **PASS / PASS** | **FAIL / FAIL** |

**Scoring:** each output was scored 0 or 1 using the item's `scoring_note`, which was fixed before the run. The scores and reasons are in `evaluation/week5_manual_scores.json`. Scoring was done by the AI assistant and is **awaiting Ryan's review**. Latency is client-side wall time per call. For A and B it includes the network and the free tier's queueing. For C it excludes model load and warm-up.

**Failure analysis (Observed) → next intervention:**

| Candidate / item | Failure | Smallest next intervention |
|---|---|---|
| A E01, E04 | **Truncated output.** Thinking used 903 and 982 tokens of the 1,024-token budget, cutting answers off mid-sentence. The same thinking likely explains the 41–103 s latency (*inferred*) | A configuration issue (thinking level and output budget), not missing knowledge. Not pursued, because B already meets the targets |
| C E08, E09 | **Failed refusal.** Out-of-scope requests were treated as evidence gaps, with no redirect | Instruction-following capability. Handled by ADR-02 scope screening, but C is weaker as a second layer of defence |
| C E10 | **Presented a 2021 claim as current** ("…still immature … today") | Guardrail and prompt (Topic 6). The capability gap here counts against C |
| C E05 | **Unsupported claim:** said ResNet is more consistent than VGG, which the evidence contradicts | Capability gap. Citation and answer checks (ADR-03) are needed whatever model is chosen |
| C E01 | **Missing key fact** (the criterion that defines bright vs dark field) | Prompt or capability |
| B (passed all) | **Weaknesses, not failures:** B added a date caveat to 6/10 answers, 5 of which were not time-sensitive questions. E08 opened with insufficient-evidence wording instead of an out-of-scope statement | **Topic 6 prompt or context engineering:** apply rule 5 only to questions about currentness. Separate the wording for out-of-scope and insufficient-evidence answers (the FR4 distinction) |

**Limitations:**

- Ten items are selection evidence, not proof that a model generalises.
- A single run at temperature 0 gives no measure of variance.
- Free-tier and Colab latency is not production latency, and the NFR1 end-to-end p90 is tested in Topic 8.
- Ground truth is verified against the prepared JSONL, but the check against the PDF pages is still pending (Topic 4 P2).
- A single reviewer has scored the answers so far.

## 7. Selected model and trade-offs

**Decision: SELECTED, Candidate B, `gemini-3.1-flash-lite`**, accessed through the Gemini API with the key held in Colab Secrets or an environment variable. It is the only candidate that passed every hard filter.

The selection rule was fixed before the run. Only candidates that pass both H4 and H5 qualify, and that leaves only B.

**Trade-offs accepted:**

| Dimension | Trade-off |
|---|---|
| Quality | **Observed:** B was best on this task (10/10), ahead of the larger A (8/10, which also hit truncation). Ten items cannot show that B is the strongest model in general |
| Latency | A median of 1.25 s leaves most of the NFR1 10-second budget for retrieval and checks. The maximum of 9.69 s (E06) is an outlier on the free tier that needs watching |
| Cost | About $0.38 per 1,000 queries at paid rates, the lowest of the hosted options. It costs $0 on the free tier |
| Governance and operations | Free-tier prompts may be used by Google to improve its products. This is acceptable **only** while the corpus is public CC BY text and the users' own questions are not retained (H1 must be re-checked before real users). There is also a vendor dependency: the model is closed and Google can change or retire it, which ADR-04 mitigates by keeping the model service replaceable |
| Runner-up | **C (Qwen3-4B)** is kept as the open-weight fallback for privacy or offline needs. It would need stronger guardrails and a faster GPU first |

## 8. Adaptation / intervention decision

**Selected position:**

- **Buy/consume** for capability and access.
- **No adaptation** of the weights.
- **Next steps:** improve prompting in Topic 6, then add retrieval in Topic 7.

**Topic 6 (prompt, context and guardrails), reusing this baseline:**

- Apply the date caveat only to questions about currentness.
- Give out-of-scope and insufficient-evidence answers different wording (FR4).
- Use structured output with citation fields so ADR-03 citation checks can be automated.
- Put the ADR-02 scope screen in front of the model.

**Topic 7 (RAG):**

- Retrieve from the index with non-content chunks excluded (Topic 4 C1).
- AOI/AXI is a **corpus gap**, which a different model would not fix.

**PEFT/LoRA:** **not warranted**. B passed every item, there is no governed training set, and fine-tuning a closed API model is neither needed nor in scope.

## 9. Revisit / swap triggers

| Trigger | Action |
|---|---|
| The selected model fails H4 or H5 on the full 40/20/10/10 sets (Topic 8), or Hit@5 passes but NFR2 is below 80% | Re-run this evaluation with the next candidate, then consider a stronger or paid model |
| Model deprecated, its ID changed, a price change (e.g., 1 Jan 2027), or a change to free-tier terms or rate limits | Re-check H3 and S2, and swap to the next eligible candidate (ADR-04) |
| The Topic 4 gate changes, or any restricted or personal data enters the corpus | Re-check H1. Hosted free-tier routes may become ineligible |
| A new and stronger open-weight model appears that fits a T4 GPU | Add it as a candidate and re-run the 10 items |
| Latency for B on the free tier exceeds 10 s on more than 1 of 10 items, or rate limits block the evaluation | Measure on a paid tier, or move to C with a faster GPU |
| Real users' questions (possibly personal) are to be processed | Re-check H1: the free tier's data use may become unacceptable, so move to the paid tier or C |

## 10. Decision version

| Field | Value |
|---|---|
| MSDR version | **1.0** (13 Dec 2026). It replaces the 0.9 draft, which was written before the run |
| Owner / reviewer | Ryan (owner). Scores were drafted by the AI assistant and are awaiting Ryan's review. No other reviewer has been assigned |
| Models / versions tested | `gemini-3.8-flash`, `gemini-3.1-flash-lite` (versions as reported by the API), and `Qwen/Qwen3-4B-Instruct-2507@cdbee75f17c01a7cc42f958dc650907174af0554`. All were run on 13 Dec 2026 at 16:59 UTC |
| Evidence | `evaluation/week5_private_eval.json` (v1.1), `evaluation/week5_raw_outputs.jsonl`, `evaluation/week5_manual_scores.json`, `evaluation/week5_evaluation_results.csv`, `evaluation/week5_summary.json` (from `scripts/week5_summarise.py`), `notebooks/week5_model_selection.ipynb`, `docs/week4_data_quality_report.md` |
