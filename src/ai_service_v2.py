"""Topic 7: version 2 of the AI service. It finds its own evidence (RAG).

V1 (src/ai_service.py) needs the caller to supply the passages. V2 needs only the question:
    1. V1 question checks   2. search the approved chunks   3. stop if nothing is close enough
    4. V1 service: evidence check, prompt, model, output check, sources

Example:
    from src.ai_service_v2 import answer_question
    answer_question("What is back lighting used for?")

All V1 controls are reused. V1 itself is not changed.
"""
import time

from src import ai_service as v1
from src import retriever

CONFIG = retriever.CONFIG


def get_config():
    """V1 model and settings with prompt V4."""
    prompt = CONFIG["prompt"]
    text = [(v1.ROOT / prompt[name]).read_text(encoding="utf-8") for name in ("prompt_file", "output_contract")]
    return dict(v1.get_config(prompt["based_on"]), id=prompt["id"], prompt_file=prompt["prompt_file"],
                system="\n".join(text))


def find_evidence(question, search):
    """Return (action, reason, search result). Only ALLOW continues to the V1 service."""
    # The V1 question checks run first, so a blocked question is never searched
    safe_question = v1.mask_personal_data(question) if isinstance(question, str) else question
    action, reason = v1.check_input(safe_question, [])
    if reason != "no_evidence":
        return action, reason, {}
    try:
        found = search(safe_question)
    except Exception as error:                       # details are never shown to the user
        print("Search failed:", type(error).__name__)
        return "REVIEW", "search_error", {}
    # Second scope check (ADR-02): nothing in the two papers is close to the question
    if found["top_similarity"] < CONFIG["retrieval"]["min_similarity"]:
        return "REFUSE", "out_of_scope", found
    return "ALLOW", "evidence_found", found


def answer_question(question, search=retriever.search, invoke=v1.call_gemini):
    """Answer one question from the approved papers."""
    start = time.perf_counter()
    action, reason, found = find_evidence(question, search)
    payload = {"question": question, "external_context": found.get("evidence_ids", [])}
    if action == "ALLOW":
        response = v1.run_service(payload, get_config(), invoke=invoke)
    else:                                            # V1 writes the safe message, model not called
        response = v1.run_service(payload, get_config(), invoke=invoke,
                                  input_check=lambda question, passages: (action, reason))
        response["message"] = CONFIG["messages"].get(reason, response["message"])

    # Topic 4 action P2: more chunks with flattened tables need the warning
    sources = (response["result"] or {}).get("sources", [])
    warning = v1.RULES["warnings"]["table"]
    if warning not in response["warnings"] and any(
            s["record_id"] in CONFIG["table_record_ids_added"] for s in sources):
        response["warnings"].append(warning)

    response["retrieval"] = {k: v for k, v in found.items() if k != "ranked_ids"}
    response["versions"].update(integration="integration-v2.0", retrieval=CONFIG["version"])
    response["latency_seconds"] = round(time.perf_counter() - start, 3)
    return response
