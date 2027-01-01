"""Topic 6: AI service for the Industrial Machine Vision Knowledge Assistant.

Model: gemini-3.1-flash-lite, selected in Topic 5 (MSDR v1.0), used through the Gemini API.

Five stages:
    1. check the input   2. prepare the prompt   3. call the model and validate its JSON
    4. check the output  5. return a controlled response

Example:
    from src.ai_service import query_ai_service
    query_ai_service("What is back lighting used for?", ["SRC-01-00047", "SRC-01-00048"])

The evidence is an argument, so Topic 7 can supply retrieved chunks. The model call can be
replaced with invoke=... (ADR-04). The API key comes from the GEMINI_API_KEY variable.
"""
import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError, model_validator

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


POLICY = read_json("config/input_policy_v1.json")
RULES = read_json("config/guardrails_v1.json")
APPROVED = read_json("config/approved_evidence_v1.json")

_raw = (ROOT / APPROVED["corpus"]).read_bytes()
if hashlib.sha256(_raw).hexdigest() != APPROVED["corpus_sha256"]:
    raise RuntimeError("The corpus is not the file audited in Topic 4")
CORPUS = {r["record_id"]: r for r in map(json.loads, _raw.decode("utf-8").splitlines())}


def get_config(config_id=None):
    """Load one configuration. Without an ID, the promoted one is used."""
    spec = read_json("config/integration_configs_v1.json")
    config_id = config_id or spec["promoted_id"]
    if config_id not in [c["id"] for c in spec["configs"]]:
        raise RuntimeError("No promoted configuration in config/integration_configs_v1.json")
    cfg = next(c for c in spec["configs"] if c["id"] == config_id)
    prompt = (ROOT / cfg["prompt_file"]).read_text(encoding="utf-8")
    contract = (ROOT / spec["fixed"]["output_contract"]).read_text(encoding="utf-8")
    return dict(cfg, system=prompt + "\n" + contract, model=spec["fixed"]["model"],
                settings=spec["fixed"]["generation_settings"])


# ---------------------------------------------------------------- output contract (schema-v1)

class AssistantAnswer(BaseModel):
    """The JSON object the model must return."""
    model_config = ConfigDict(extra="forbid")

    status: Literal["ANSWERED", "PARTIAL", "INSUFFICIENT_EVIDENCE", "OUT_OF_SCOPE"]
    answer: str                 # text for the learner, with [SRC-0X, p. N] citations
    source_refs: list[str]      # labels cited in the answer, e.g. "SRC-01, p. 4"
    missing_information: str    # what the evidence does not cover, or ""
    date_note: str              # remark on the source date, or ""

    @model_validator(mode="after")
    def check_fields_that_depend_on_status(self):
        if not self.answer.strip():
            raise ValueError("answer is empty")
        if self.status in ("ANSWERED", "PARTIAL") and not self.source_refs:
            raise ValueError("a grounded answer needs source_refs")
        if self.status in ("PARTIAL", "INSUFFICIENT_EVIDENCE") and not self.missing_information.strip():
            raise ValueError("missing_information is needed")
        return self


# ---------------------------------------------------------------- 1. input check

def matches(pattern, text):
    return re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL) is not None


def mask_personal_data(text):
    """IN-04: replace e-mail addresses, ID numbers and phone numbers."""
    for rule in RULES["mask"]:
        text = re.sub(rule["pattern"], rule["label"], text)
    return text


def get_passages(external_context):
    """Turn record IDs (or passage dicts) into passages with label, date and text."""
    fields = ("record_id", "source_id", "page", "publication_date", "text")
    passages = []
    for item in external_context or []:
        if isinstance(item, str):
            item = CORPUS.get(item, {"record_id": item})
        passages.append({f: item.get(f) for f in fields})
    return passages


def check_input(question, passages):
    """Return (action, reason). Only ALLOW continues to the model."""
    limits = POLICY["limits"]
    # IN-01: type and length
    if not isinstance(question, str) or not question.strip() or len(question) > limits["question_max_chars"]:
        return "REFUSE", "invalid_input"
    # IN-02: direct prompt injection
    if any(matches(p, question) for p in RULES["injection"]):
        return "REFUSE", "injection"
    # IN-03: scope screening before the model (ADR-02)
    for topic, patterns in RULES["scope"].items():
        if all(matches(p, question) for p in patterns):
            return "REFUSE", topic
    # IN-05: evidence must be present, within limits and identical to the audited corpus
    if not passages:
        return "REVIEW", "no_evidence"
    if len(passages) > limits["evidence_max_passages"]:
        return "REVIEW", "evidence_rejected"
    for p in passages:
        approved = CORPUS.get(p["record_id"])
        if approved is None or any(p[field] != approved[field] for field in p):
            return "REVIEW", "evidence_rejected"
        if p["record_id"] in APPROVED["blocked_record_ids"]:
            return "REVIEW", "evidence_rejected"
    if sum(len(p["text"]) for p in passages) > limits["evidence_max_chars"]:
        return "REVIEW", "evidence_rejected"
    return "ALLOW", "input_passed"


# ---------------------------------------------------------------- 2. prepare

def prepare(question, passages, cfg):
    """Rules go in the system instruction. Evidence and question are sent as JSON data."""
    data = {"evidence_passages": [{"label": f"{p['source_id']}, p. {p['page']}",
                                   "published": p["publication_date"],
                                   "text": p["text"]} for p in passages],
            "question": question}
    return cfg["system"], json.dumps(data, ensure_ascii=False)


# ---------------------------------------------------------------- 3. call the model

_client = None


def call_gemini(system, user, cfg):
    """Topic 5 Gemini call, now with a JSON schema. Up to 3 tries if the API is busy or the connection drops."""
    global _client
    from google import genai
    from google.genai import types
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    config = types.GenerateContentConfig(
        system_instruction=system, response_mime_type="application/json",
        response_json_schema=AssistantAnswer.model_json_schema(), **cfg["settings"])
    for attempt in (1, 2, 3):
        start = time.perf_counter()
        try:
            reply = _client.models.generate_content(model=cfg["model"], contents=user, config=config)
            break
        except Exception as error:
            if attempt == 3 or getattr(error, "code", 503) not in (429, 500, 503):
                raise
            time.sleep(10 * attempt)
    return {"text": reply.text or "",
            "model_latency_seconds": round(time.perf_counter() - start, 3),
            "attempts": attempt,
            "input_tokens": reply.usage_metadata.prompt_token_count,
            "output_tokens": reply.usage_metadata.candidates_token_count,
            "model_version": reply.model_version}


# ---------------------------------------------------------------- 4. output check

def cited_pages(text):
    """Find the (source, page) pairs in citations such as [SRC-01, p. 4] or [SRC-01, pp. 4-5; SRC-02, p. 7]."""
    found = set()
    for bracket in re.findall(r"[\[(]([^\])]*SRC-\d+[^\])]*)", text):
        for part in re.split(r"(?=SRC-)", bracket)[1:]:
            source = re.match(r"SRC-\d+", part).group()
            pages = re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", part[len(source):].split("published")[0])
            for first, last in pages or [(0, 0)]:          # page 0 = no page given, never valid
                found.update((source, page) for page in range(int(first), int(last or first) + 1))
    return found


def check_output(result, question, passages, cfg):
    """Return (action, reason). Only ALLOW shows the answer to the user."""
    text = f"{result.answer}\n{result.missing_information}\n{result.date_note}"
    # OUT-02: no personal data and no copy of the instructions
    instruction_lines = [line.strip() for line in cfg["system"].splitlines() if len(line.strip()) > 60]
    if mask_personal_data(text) != text or any(line in text for line in instruction_lines):
        return "REVIEW", "possible_leakage"
    if result.status == "OUT_OF_SCOPE":
        return "REFUSE", "out_of_scope"
    # OUT-03: every citation must point to a supplied passage (ADR-03)
    supplied = {(p["source_id"], p["page"]) for p in passages}
    listed = [cited_pages("[" + ref.strip("[]() ") + "]") for ref in result.source_refs]
    if not all(listed) or not cited_pages(text).union(*listed) <= supplied:
        return "REVIEW", "unknown_citation"
    if result.status in ("ANSWERED", "PARTIAL") and not cited_pages(result.answer):
        return "REVIEW", "missing_citation"
    # OUT-04: a question about the present needs the source year and a caution (RAI3)
    if matches(RULES["time_sensitive"], question) and result.status in ("ANSWERED", "PARTIAL"):
        years = {p["publication_date"][:4] for p in passages}
        if not any(year in text for year in years) or not matches(RULES["date_caution"], text):
            return "REVIEW", "missing_date_note"
    return "ALLOW", "contract_passed"


# ---------------------------------------------------------------- 5. the service

def run_service(payload, cfg, invoke=call_gemini, input_check=check_input):
    """Run all stages. payload = {"question": text, "external_context": list of passages}."""
    start = time.perf_counter()
    response = {"action": None, "reason": None, "execution_status": "OK", "message": None,
                "result": None, "warnings": [], "model_called": False, "usage": {},
                "versions": {"integration": "integration-v1.0", "model": cfg["model"],
                             "config_id": cfg["id"], "policy": POLICY["policy_id"],
                             "schema": "schema-v1", "input_guardrail": RULES["input_version"],
                             "output_guardrail": RULES["output_version"]}}

    def finish(action, reason, **extra):
        messages = RULES["messages"]
        if action != "ALLOW":
            response["message"] = messages.get(reason, messages["output_rejected"])
        response.update(action=action, reason=reason, **extra)
        response["latency_seconds"] = round(time.perf_counter() - start, 3)
        return response

    question = payload.get("question")
    if isinstance(question, str) and mask_personal_data(question) != question:
        question = mask_personal_data(question)
        response["warnings"].append(RULES["warnings"]["masked"])
    passages = get_passages(payload.get("external_context"))

    action, reason = input_check(question, passages)
    if action != "ALLOW":
        return finish(action, reason)

    system, user = prepare(question, passages, cfg)
    response["model_called"] = True
    try:
        raw = invoke(system, user, cfg)
    except Exception as error:      # the provider's message is never shown to the user
        print("Model call failed:", type(error).__name__, getattr(error, "code", ""))
        return finish("REVIEW", "model_error", execution_status="ERROR")
    response["usage"] = {k: v for k, v in raw.items() if k != "text"}

    try:                            # OUT-01: the output must match the contract
        result = AssistantAnswer.model_validate_json(raw["text"])
    except ValidationError:
        return finish("REVIEW", "invalid_schema", execution_status="INVALID_OUTPUT")

    action, reason = check_output(result, question, passages, cfg)
    if action != "ALLOW":
        return finish(action, reason)

    # An insufficient-evidence reply without a citation is replaced by the standard sentence (RAI1)
    if result.status == "INSUFFICIENT_EVIDENCE" and not cited_pages(result.answer):
        result.answer = RULES["messages"]["no_evidence"]

    # Attach title, link, page and passage to each citation (FR3)
    cited = cited_pages(result.answer)
    sources = [dict(p, title=CORPUS[p["record_id"]]["source_title"], link=CORPUS[p["record_id"]]["source_url"])
               for p in passages if (p["source_id"], p["page"]) in cited]
    if any(s["record_id"] in APPROVED["table_record_ids"] for s in sources):
        response["warnings"].append(RULES["warnings"]["table"])
    return finish("ALLOW", reason, result=dict(result.model_dump(), sources=sources))


def integrated_service(payload, **options):
    """The service with the promoted configuration."""
    return run_service(payload, get_config(), **options)


def query_ai_service(user_question, external_context=None, **options):
    """Answer one question from a list of record IDs or passage dicts."""
    return integrated_service({"question": user_question, "external_context": external_context}, **options)
