# Model Selection Decision Record (MSDR): Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 5 Lab · **MSDR version:** 0.9 (draft) · **Date:** 13 December 2026 · **Owner:** Ryan
**Decision status:** **PROVISIONAL, pending execution.** Part A (framing, candidates and hard filters) and the 10-item evaluation specification are complete. Part B results will be added once `notebooks/week5_model_selection.ipynb` has been run in Colab. No scores, latencies or costs appear below until they have been measured.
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
| Test status | Pending execution | Pending execution | Pending execution |

## 4. Seven-axis comparison

| Axis | A: Gemini 3.8 Flash | B: Gemini 3.1 Flash-Lite | C: Qwen3-4B-Instruct-2507 |
|---|---|---|---|
| Data privacy / provider handling | Free-tier prompts may be used to improve Google products (pricing page). Acceptable only for public CC BY evidence. No user data is sent | Same as A | Runs inside the Colab session, and no prompts go to a model provider |
| Lineage / transparency / licence | Proprietary weights; training data not disclosed. Pinned by model ID plus the logged `model_version` | Same as A | Open weights under Apache-2.0, with a model card. Pinned by revision SHA |
| Performance evidence | No public benchmark that compares on this task; **N.V.** Public leaderboards do not test grounded QA on this corpus. To be measured by the mini evaluation | Same as A. A Flash-Lite tier is *inferred* to have lower quality than Flash | Same; to be measured. The smaller model is an *inferred* risk for following the refusal and citation rules |
| Functionality for the architecture | A system instruction, long context, and usage metadata for cost tracking | Same as A | A chat template with a system role and a context window of 262K tokens per the model card. Token counts come from the tokenizer |
| Control / deployment | Low control: the vendor can deprecate or change the model (ADR-04 risk) | Same as A | High control: version pinned, and can run offline |
| Cost / TCO | Free tier: $0. Paid list prices: $0.75 per 1M input tokens and $3.75 per 1M output tokens (pricing page, checked 13 Dec 2026). A price increase is announced from 1 Jan 2027. TCO also includes the risk of hitting rate limits | Paid: $0.25 per 1M input and $1.50 per 1M output | No token fee. The cost is GPU time (the free Colab T4 has session limits, and a paid GPU is needed for an always-on deployment). Model load time is measured |
| Engineering / operational effort | Low: a single SDK call | Low | Medium: GPU runtime, about 8 GB of fp16 weights to download, and Transformers versions to manage |

## 5. Hard-filter results

| ID | Requirement / risk | Hard / soft | Threshold | Stage |
|---|---|---|---|---|
| **H1** | Topic 4 rights and privacy (RAI): only permitted data may leave the environment | HARD | Only CC BY public evidence is sent, and no personal data | Before evaluation |
| **H2** | FR3/FR4: text in, text out, with a system instruction | HARD | Accepts a system prompt plus the evidence; returns text | Before evaluation |
| **H3** | Project constraint (no purchase, semester budget) | HARD | Can be run at $0 on a free tier or free Colab | Before evaluation |
| **H4** | NFR1 (p90 ≤ 10 s end-to-end) | HARD | The model step's **median ≤ 6 s and maximum ≤ 10 s** on the 10 items. This leaves ≥ 4 s for retrieval and other steps; it is a Topic 5 sub-budget, not the NFR1 test itself | Pending evaluation |
| **H5** | NFR2/RAI1 (mandatory acceptance for this stage) | HARD | Task success **≥ 8/10** on the predefined rubric (80%, matching the NFR2 target) | Pending evaluation |
| **S1** | NFR2/FR4/RAI2 quality | SOFT | Prefer higher task success and citation presence | During evaluation |
| **S2** | ADR-04 / TCO | SOFT | Prefer lower cost and lower vendor lock-in when quality is tied | Before and during evaluation |
| **S3** | FR4 out-of-scope (2 items) | SOFT | Prefer a model that also refuses out-of-scope requests by itself. This is SOFT, not HARD: in the Week 2 architecture (ADR-02), out-of-scope requests are stopped by scope screening *before* the model is called, so model-level refusal is a second layer of defence. FR4 is still tested end to end in Topic 8 (≥ 9/10) | During evaluation |

| Candidate | Hard checks | Pre-evaluation outcome |
|---|---|---|
| A | H1 PASS (public CC BY text only); H2 PASS (system instruction documented); H3 PASS (free tier); H4 and H5 Pending evaluation | **Eligible** |
| B | H1 PASS; H2 PASS; H3 PASS; H4 and H5 Pending | **Eligible** |
| C | H1 PASS (runs locally); H2 PASS (chat template with system role); H3 PASS (free Colab T4); H4 and H5 Pending | **Eligible** |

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

| Acceptance check | A | B | C |
|---|---|---|---|
| Attempted / completed / scored / errors | Pending | Pending | Pending |
| Task success (out of 10 planned) | Pending | Pending | Pending |
| By type: capability /5 · gap /2 · out-of-scope /2 · date /1 | Pending | Pending | Pending |
| Median / max latency (s) | Pending | Pending | Pending |
| Tokens in / out, and estimated cost at paid rates | Pending | Pending | N/A (no token fee), GPU time |
| H4 / H5 acceptance | Pending | Pending | Pending |

**Failure analysis:** Pending. Each failure will be mapped to the next appropriate intervention:
- instruction or format failure → Topic 6
- missing knowledge → Topic 7
- capability failure → a stronger candidate

**Limitations:**
- Ten items are evidence for selection, not proof that a model generalises.
- Ground-truth pages are checked against the prepared JSONL, not yet against the PDF.
- Latency from a free tier and from Colab is not production latency.

## 7. Selected model and trade-offs

**Status: PROVISIONAL, pending execution.** No model is selected until H4 and H5 have been measured.

**Selection rule, set before the run:**
- Among the candidates that pass H4 and H5, choose the one with the highest task success.
- If task success ties, prefer the candidate with more out-of-scope passes (S3).
- If that ties, prefer the one with fewer failures on knowledge-gap items.
- If that also ties, prefer lower cost and lock-in (S2), which favours C and then B.

If no candidate passes, record HOLD and act as described in §8.

## 8. Adaptation / intervention decision

- **Now:** no adaptation (use the model as adopted or bought).
- **Topic 6:** prompting and context engineering, structured output with citation fields, and guardrails for scope and refusal.
- **Topic 7:** RAG with Topic 4 C1 filtering. Missing knowledge such as AOI/AXI is a **corpus gap** that no choice of model fixes.
- **PEFT/LoRA:** **not warranted.** There is no governed training set and no baseline failure pattern yet. It would be reconsidered only if a stable behavioural gap remains after Topics 6 and 7.

## 9. Revisit / swap triggers

| Trigger | Action |
|---|---|
| The selected model fails H4 or H5 on the full 40/20/10/10 sets (Topic 8), or Hit@5 passes but NFR2 is below 80% | Re-run this evaluation with the next candidate, then consider a stronger or paid model |
| Model deprecated, its ID changed, a price change (e.g., 1 Jan 2027), or a change to free-tier terms or rate limits | Re-check H3 and S2, and swap to the next eligible candidate (ADR-04) |
| The Topic 4 gate changes, or any restricted or personal data enters the corpus | Re-check H1. Hosted free-tier routes may become ineligible |
| A new and stronger open-weight model appears that fits a T4 GPU | Add it as a candidate and re-run the 10 items |

## 10. Decision version

| Field | Value |
|---|---|
| MSDR version | 0.9 draft (13 Dec 2026). Version 1.0 will follow once the results are in |
| Owner / reviewer | Ryan (owner). No reviewer has been assigned |
| Models / versions tested | Pending. Exact `model_version` and the Qwen revision SHA will be recorded from the run log |
| Evidence | `evaluation/week5_private_eval.json`, `notebooks/week5_model_selection.ipynb`, `evaluation/week5_evaluation_results.csv` (to be added), `docs/week4_data_quality_report.md` |
