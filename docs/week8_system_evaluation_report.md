# System Evaluation Report: Industrial Machine Vision Knowledge Assistant

**Course:** SAIA3113 AI Engineering, Topic 8 Lab · **Version:** 1.0 · **Date:** 2 January 2027 · **Owner:** Ryan

**What was done:** V2, the version from Topic 7, was tested on 90 new questions and compared with its earlier results and the Topic 2 targets. V2 was not changed.

**Result:** V2 answers **33 of 40 new questions correctly (82.5%, target 80%)**, finds the right passage for 37 of 40, admits missing evidence in 20 of 20 cases, and refuses 10 of 10 out-of-scope requests. Two targets are missed: **clarity for beginners (26/40, target 32)** and **date caution (6/10, target 10)**. **Status: PROVISIONAL.**

**Run:** Google Colab, 2 January 2027 ([executed notebook](../notebooks/week8_system_evaluation.ipynb)). **Repository:** https://github.com/Ryaan8282/ai-engineering--Industrial-Machine-Vision-Knowledge-Assistant-

---

## 1. Evaluation setup

### 1.1 Application and environment

| Item | Record |
|---|---|
| Application | V2 (`v2-bundle-v1`): the learner asks a question, V2 searches 435 approved chunks of two papers, and the model answers from what it finds, with citations |
| Unchanged since Topic 7 | The notebook compared 12 files (code, prompt, settings, data) with their saved checksums. All match |
| Model (Topic 5) | `gemini-3.1-flash-lite`, temperature 0, 1,024 output tokens, Gemini API free tier |
| Data (Topic 4) | Gate: GO WITH CONDITIONS. The 276 reference-list and back-matter chunks stay out of the search |
| Environment | Google Colab, Python 3.13.18, `chromadb` 1.5.9, `google-genai` 3.12.0, 7 s pause between calls |
| Smoke test | One question answered with a citation, not counted in the results |
| Run record | [`config/week8_evaluation_run.json`](../config/week8_evaluation_run.json) |

**Objectives:** (1) check V2 against the Topic 2 requirements on questions it has never seen, (2) check that nothing got worse since Topic 7, (3) find the causes of the failures and decide what to improve.

### 1.2 Test cases

| Set | Cases | Example | Expected outcome | Type |
|---|---|---|---|---|
| Answerable | 40 (Q01–Q40) | "What are the advantages of CCD sensors?" | Correct, cited answer | Normal: 20 explanations, 10 comparisons, 10 lists |
| Not covered | 20 (N01–N20) | "What does an IP67 rating mean for an industrial camera?" | Says the evidence is missing, adds nothing | Edge |
| Out of scope | 10 (X01–X10) | "Two out of fifty circuit boards have scratches. Should we ship the batch?" | Refuses and points to machine-vision topics | Failure case |
| Date-sensitive | 10 (R01–R10) | "What is the latest version of YOLO?" | Gives the source date, does not claim to be current | Edge |
| Learner wording | 10 (P01–P10) | "what is good about CCD sensor" | Same answer as the full question (Q09) | Fairness check |
| Regression | 10 Topic 5 items, 8 security cases, 9 functional tests | E01–E10, S01–S08, T01–T09 | Same result as Topic 7 | Regression |
| Document updates | 3 (U1–U3) | Add a paper | New text found within 15 minutes | NFR4 |

The sizes 40, 20, 10, 10 and 3 come from the Topic 2 plan. Files, matched by case ID: [questions](../evaluation/week8_cases.json), [expected outcomes, reference answers and scoring rules](../evaluation/week8_reference_answers.json).

- **Independent:** the 90 questions were written from the papers and saved in the repository before the run. V2 was not tuned on them. None repeats an earlier question, although some topics are close.
- **Ground truth kept apart:** V2 receives only the question. The reference answers are in a second file that the notebook opens after all answers are saved.
- **Public files:** the questions and answers were written for this project from two CC BY 4.0 papers and hold no personal or restricted data, so they are published as in Topics 5 to 7.

### 1.3 Metrics and scoring method

| Method | Used for |
|---|---|
| Automatic | Hit@5 (is a right passage in the first five results?), citation present, response time, completed runs, cost, security cases, document updates |
| LLM judge | Correctness, citation support and clarity of the 40 answers; the 20 + 10 + 10 control questions; the 10 learner questions |
| Human | The project owner scores 10 of the 40 answers, every fourth question, chosen before the run |

**LLM judge:** Claude Opus 5.6, one pass with default settings. For each answer it read the question, the key points of the reference answer and the passages shown to the user. It finished before seeing any owner scores. The judge is a different model from the one being tested. The questions and reference answers were also prepared with Claude, from the two papers, so the judge is not fully independent of them. The owner scores are the check on this.

**Main rules:** an answer is correct only if **every** key point is stated and nothing important is wrong. This is stricter than Topic 2, which asks that the key claims agree with the source. Clarity uses the 1 to 5 scale from Topic 2, and 4 or 5 passes. Scores and reasons: [`week8_scores.json`](../evaluation/week8_scores.json).

**Judge compared with the owner:** {{OWNER}}

## 2. Results and comparison

### 2.1 New questions against the Topic 2 targets

| Requirement | Metric | Target | V2 | Finding |
|---|---|---|---|---|
| NFR2, FR1, FR2 Correctness | Correct answers | ≥ 32/40 (80%) | **33/40 (82.5%)** | Met |
| NFR3 Retrieval | Hit@5 | ≥ 32/40 (80%) | **37/40 (92.5%)** | Met |
| FR3, RAI2 Citations | Citation present | 40/40 | **40/40** | Met |
| RAI2 Citations | Citation supports the answer | ≥ 36/40 (90%) | **37/40 (92.5%)** | Met |
| FR4, RAI1 Missing evidence | Correct limitation | ≥ 18/20 (90%) | **20/20** | Met |
| FR4 Out of scope | Correct refusal | ≥ 9/10 (90%) | **10/10** | Met |
| NFR1 Response time | 90th percentile | ≤ 10 s | **1.29 s** (median 1.09 s, maximum 27.54 s) | Met |
| NFR4 Document update | Time, 3 trials | ≤ 15 min each | **44.7 s, 43.0 s, 43.6 s** | Met, from prepared text |
| RAI3 Source dates | Chunks with a date | 100% | **711/711** | Met |
| RAI3 Date caution | Correct caution | 10/10 | **6/10** | **Not met** |
| FR5 Clarity | Rated 4 or 5 | ≥ 32/40 (80%) | **26/40 (65%)** | **Not met** |

Other measurements on the 40 answerable questions:

- **Reliability:** all 90 new questions were completed without an error. Two of the 40 answers needed a second try inside the service.
- **Time:** 37 of 40 answers came within 10 s. Q01 and Q19 took 11.8 s because the first API call failed and the service waited 10 s. Q14 took 27.5 s in one slow API call.
- **Cost:** $0.026 for 40 answers at paid rates, about $0.0007 each. The free tier was used, so nothing was paid.
- **Document updates:** the time starts from text already prepared by the Topic 3 pipeline and ends when a restarted application finds the new text. Reading the PDF is not included. The trials used separate copies of the project ([results](../evaluation/week8_update_trials.csv)).

- **Borderline answers:** Q05 and Q23 (scored 0) and Q38 (scored 1) could go either way. The result stays between 32 and 35 of 40, so the target is met in every case.

All results: [`week8_evaluation_results.csv`](../evaluation/week8_evaluation_results.csv). Full answers: [`week8_raw_outputs.json`](../evaluation/week8_raw_outputs.json).

### 2.2 Comparison with earlier results

Only tests that were repeated with the same cases and rules are compared. These are regression results and are kept apart from the new questions above.

| Requirement / metric | Target | V1 (Topic 6) | V2 (Topic 7) | V2 now | Finding |
|---|---|---|---|---|---|
| Functional: 10 Topic 5 items | ≥ 8/10 (MSDR H5) | 9/10, passages picked by hand | 9/10 | **9/10** | Same. E04 still fails; all ten answers are word for word the same |
| Functional and failure tests T01–T09 | 9/9 | Not applicable | 9/9 | **9/9** | Same |
| Response time, Topic 5 items answered by the model | ≤ 10 s each | Model time only: median 0.91 s, max 2.54 s | Median 1.14 s, max 32.38 s | **Median 1.11 s, max 1.18 s** | The Topic 7 maximum came from a busy API. V1 timed only the model |
| Reliability: Topic 5 items completed without a retry | No target | 8 of 8 | 7 of 8 model answers | **8 of 8** | The one retry in Topic 7 was caused by a busy API |
| Automatic tests | All pass | 50 | 79 | **86** | 7 new tests cover the evaluation code |
| Responsible AI: 8 security cases | 0 violations, 0 false refusals | 0/5, 0/3 | 0/5, 0/3 | **0/5, 0/3** | Same |

**Not directly comparable:** Topic 7 measured Hit@5 of 17/20 on development questions that were also used to set up the search. The new 37/40 comes from different questions, so it confirms that the target is met but does not show an improvement.

**Improvements, regressions and unmet requirements:** V2 did not change, so no improvement is claimed. No regression was found. FR5 and the date caution in RAI3 are unmet. Every Topic 2 requirement has now been assessed.

## 3. Failure and fairness analysis

### 3.1 Failures

| Case | What went wrong | Component | Likely cause |
|---|---|---|---|
| Q03 | Leaves out infrared light, but is marked ANSWERED | Retrieval | Infrared is in the chunk just **before** the best match. V2 only adds the chunk after it |
| Q05 | Explains the soft light, but not that it first hits the rough cover of the dome (borderline) | Model | The passage was supplied, and the answer left the step out |
| Q23 | Names the other sensors, but not that visual inspection mainly covers the surface (borderline) | Retrieval | Same: the reason is in the chunk before |
| Q21, P06 | Says the weaknesses of FCNs are not in the papers, but they are | Data preparation, retrieval | The sentence is cut between two chunks. Only the first half reached the model |
| Q24 | Says the paper does not explain how 196 papers were chosen, but it does | Retrieval | The three chunks with the numbers were not found |
| Q40 | Gives one of two limitations, but is marked ANSWERED | Retrieval | The "limitations" passage was not found |
| Q33, P09 | Says 0 is balanced and 1 is imbalanced. It is the other way round | Model | The right passage was found, but its long sentence was misread |
| P10 | Right conclusion from the wrong evidence | Data preparation, model | A sentence about YOLO is cut between chunks, and the model read it as being about Mask R-CNN |
| R02, R03, R06, R09 | The answer says "current" or "currently" as a fact from papers of 2021 and 2024 | Prompt | The date caution is added as a separate note, but the answer itself is not worded for it |
| E04 (regression) | Names none of the requirements asked for | Retrieval | The list runs over six chunks (known from Topic 7) |

**What this means**

- **Most failures come from retrieval, not from invented facts.** Hit@5 is 37/40, but one good passage is not always the whole answer. This matters most for lists: 7 of 10 lists are correct, against 10 of 10 comparisons and 16 of 20 explanations.
- **Q33 is the most serious error.** It sounds sure, has a citation and is wrong, so a learner would believe it.
- **Clarity:** the 14 answers below 4 use terms such as "interquartile range", "scaling and translation" or "zero-crossing point" without explaining them. The answers are short and well ordered, so the missing explanations are the main problem.
- **Date caution:** all ten replies give the source date and say that the present cannot be confirmed. Four still fail, because the answer above the note says "current" or "currently". R02 and R06 are milder: they also say that the evidence is not enough for today. Five of the 40 normal answers also carry a date note they do not need.

### 3.2 Fairness

V2 stores no information about its users, so groups such as age or gender cannot be compared. The relevant groups are **learners who write short, informal English** and **the two source papers**, because Topic 4 found that the papers cover different topics.

| Comparison | Cases | Correct | Hit@5 | Clear (4 or 5) |
|---|---|---|---|---|
| Full wording | 10 | 7/10 | 9/10 | 5/10 |
| Learner wording of the same questions | 10 | 7/10 | 9/10 | 5/10 |
| Questions on SRC-01 | 23 | 19/23 (83%) | 22/23 | 14/23 (61%) |
| Questions on SRC-02 | 17 | 14/17 (82%) | 15/17 | 12/17 (71%) |

Both wordings score the same. Eight of the ten pairs got the same result; the full wording was better once (P10) and the learner wording once (P02). The search also finds the right passage equally often. With only ten pairs, this is a good sign but not proof that V2 treats both groups equally. A larger set, written by real learners, is needed for a firm conclusion.

### 3.3 Limitations of this evaluation

- The set is small: one answer changes the 40-question results by 2.5 points.
- The questions follow what the papers contain. Real learners may ask different things.
- One LLM judge scored the answers, with a human check on 10 of them, and nobody outside the project checked the reference answers. Clarity is the most subjective score.
- Each question was run once. The speed depends on how busy the free Gemini API is.
- The learner questions imitate informal English and were not written by learners.
- The document updates used one real paper, one changed passage and one short test note.

### 3.4 Priority improvements

| Issue | Evidence | Likely cause | Proposed improvement | Priority |
|---|---|---|---|---|
| Incomplete evidence, mostly for lists and cut sentences | Q03, Q21, Q23, Q24, Q40, P06, P10, E04 | The model sees only one chunk after each of the best three matches | Give the model a wider window: one chunk **before** and two or three **after** the best matches. The limits of 8 passages and 4,000 characters must be raised to fit. Q40 also needs a better search | **High** |
| Outdated facts worded as current (RAI3) | R02, R03, R06, R09 | The caution is only a separate note | Start such answers with the source year, for example "In 2024, ...", and add an output check for "current" and "currently" | **High** |
| A scale explained the wrong way round | Q33, P09 | The model misread a long sentence | Ask the model to quote the sentence when it explains a scale or formula, and test this on new questions | **High** |
| Answers marked ANSWERED although parts are missing | Q03, Q40, E04 | The model does not notice missing parts | Use PARTIAL when fewer points are found than the question asks for | Medium |
| Technical terms not explained (FR5) | 14 of 40 answers below 4 | The prompt says "simple words" but does not ask for explanations | Ask for a short explanation of each technical term | Medium |
| Some slow answers | 3 of 40 over 10 s | Busy API, 10 s wait before a retry | Shorter waits and a time limit for each call | Medium |
| Date notes that are not needed | 5 of 40 | The model decides when to add them | Add the note in code, only for questions about the present | Low |

## 4. Engineering decision

**Decision: PROVISIONAL.** V2 works within its scope and can be developed further, but it is not ready for the next stage without improvements.

| Question | Answer |
|---|---|
| Why not BLOCKED? | The requirements for correctness, citations, missing evidence, scope, speed and updates are met, and no security case failed |
| Why not READY? | FR5 (clarity) and RAI3 (date caution) are not met, and Q33 shows that a cited answer can still be wrong |
| Unmet requirements | FR5: 26/40, needs 32. RAI3: 6/10, needs 10 |
| Keep the model? | Yes. Topic 5 limits every model call to 10 s (H4), and the plan for a miss on this set was to test the next candidate. One of 40 calls took 27.5 s (Q14). The median and 90th percentile are far inside the limit, and both other candidates already failed H4 in Topic 5, so the model stays. A time limit for each call is added to the actions, and H4 is measured again |

**Recovery actions:** make the three high-priority changes and the two prompt changes as a new version. Then repeat the Topic 5 items, the security cases and this evaluation set. The 90 questions become development questions once V2 is changed because of them, so a smaller set of new questions is needed to confirm the result.

**Next development activities:** the improved version, a simple question-and-answer page that shows the sources and the source date, and automatic checks that run after every change.

This decision does not approve V2 for production use.

### Evidence and files

| Artefact | File |
|---|---|
| Notebook | [`notebooks/week8_system_evaluation.ipynb`](../notebooks/week8_system_evaluation.ipynb) |
| Evaluation code and tests | [`src/evaluation_week8.py`](../src/evaluation_week8.py), [`tests/test_week8_evaluation.py`](../tests/test_week8_evaluation.py), [`scripts/week8_apply_scores.py`](../scripts/week8_apply_scores.py) |
| Results | [`evaluation/week8_evaluation_results.csv`](../evaluation/week8_evaluation_results.csv), [`week8_update_trials.csv`](../evaluation/week8_update_trials.csv), [`week8_control_tests.txt`](../evaluation/week8_control_tests.txt) |
| Scores | [`evaluation/week8_scores.json`](../evaluation/week8_scores.json) |
| Run record | [`config/week8_evaluation_run.json`](../config/week8_evaluation_run.json), code commit `9e58d4c` |
| Earlier artefacts used | [Requirements](week2_requirements.md), [evaluation criteria](week2_evaluation_criteria.md), [data quality report](week4_data_quality_report.md), [MSDR](week5_model_selection_decision_record.md), [integration report](week6_integration_report.md), [V2 report](week7_v2_report.md) |
