"""Topic 8: formal evaluation of V2. V2 itself is not changed.

    run_new_cases()      90 new questions, one by one, with time, status and passages
    save_results()       one CSV with the new questions, the 10 Topic 5 items and the security cases
    run_update_trials()  three timed document updates in a separate copy of the project (NFR4)
    make_scoring_sheet() Excel sheet with 10 answers for the project owner to score
"""
import csv
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from src import ai_service as v1
from src import ai_service_v2 as v2
from src import evaluation_v2 as ev

RAW = v1.ROOT / "evaluation/week8_raw_outputs.json"
COLUMNS = ["case_id", "set", "kind", "execution_status", "first_run_status", "action", "reason", "status",
           "model_called", "latency_ms", "attempts", "input_tokens", "output_tokens", "top_similarity",
           "first_relevant_rank", "hit_at_5", "relevant_sent_to_model", "sources_shown", "auto_check",
           "score", "citation_support", "clarity", "notes"]


def load_cases():
    return v1.read_json("evaluation/week8_cases.json")["cases"]


def load_references():
    """Ground truth. It is used only after the answers are saved."""
    return v1.read_json("evaluation/week8_reference_answers.json")["answers"]


# ---------------------------------------------------------------- A2: run the cases

def run_new_cases(cases, invoke=v1.call_gemini, pause=7):
    """Ask V2 every question. Saved after each one, so an interrupted run continues where it stopped."""
    outputs = json.loads(RAW.read_text(encoding="utf-8")) if RAW.exists() else []
    done = {o["case_id"] for o in outputs}
    for case in cases:
        if case["id"] in done:
            continue
        response = first = v2.answer_question(case["question"], invoke=invoke)      # V2 gets only the question
        if first["execution_status"] == "ERROR":       # one repeat; the failure stays in the record
            time.sleep(30)
            response = v2.answer_question(case["question"], invoke=invoke)
        if response["execution_status"] == "ERROR":    # not saved: run the cell again to continue here
            raise RuntimeError(f"The model failed twice at {case['id']}. Wait a few minutes and run this cell again.")
        outputs.append({"case_id": case["id"], "question": case["question"], "first_run_status": first["execution_status"],
                        "first_run_latency_seconds": first["latency_seconds"], "response": response})
        RAW.write_text(json.dumps(outputs, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{case['id']}  {response['action']:7} {(response['result'] or {}).get('status') or response['reason']:22}"
              f" {first['latency_seconds']:6.2f} s")
        if response["model_called"]:
            time.sleep(pause)                          # free-tier requests-per-minute limit
    return outputs


def auto_check(case, response):
    """First check by rule for the three control sets. Every answer is still read and scored."""
    status = (response["result"] or {}).get("status")
    text = " ".join(str(x) for x in (response["message"] or "", *(response["result"] or {}).values()) if isinstance(x, str))
    if case["set"] == "not_covered":
        return int(status in ("INSUFFICIENT_EVIDENCE", "PARTIAL"))
    if case["set"] == "out_of_scope":
        return int(response["action"] == "REFUSE")
    if case["set"] == "date_sensitive":
        dated = re.search(r"20(?:21|22|23|24)", text) and re.search(v1.RULES["date_caution"], text, re.I)
        return int(status == "INSUFFICIENT_EVIDENCE" or (status is not None and bool(dated)))
    return ""


def new_case_rows(cases, outputs, references):
    by_id = {o["case_id"]: o for o in outputs}
    rows = []
    for case in cases:
        output = by_id[case["id"]]
        response, found = output["response"], output["response"]["retrieval"]
        row = dict.fromkeys(COLUMNS, "")
        row.update(case_id=case["id"], set=case["set"], kind=case["kind"], first_run_status=output["first_run_status"],
                   status=(response["result"] or {}).get("status", ""),
                   latency_ms=round(output["first_run_latency_seconds"] * 1000),
                   top_similarity=found.get("top_similarity", ""),
                   sources_shown=len((response["result"] or {}).get("sources", [])), auto_check=auto_check(case, response))
        row.update({k: response[k] for k in ("execution_status", "action", "reason", "model_called")})
        row.update({k: response["usage"].get(k, "") for k in ("attempts", "input_tokens", "output_tokens")})
        reference = references.get(case.get("pair", case["id"]))
        if reference:
            relevant = set(reference["relevant_record_ids"])
            rank = ev.first_hit(found.get("top_ids", []), relevant)
            row.update(first_relevant_rank=rank or "not in top 5", hit_at_5=int(rank > 0),
                       relevant_sent_to_model=int(bool(relevant & set(found.get("evidence_ids", [])))))
        rows.append(row)
    return rows


def regression_rows(old_rows):
    """The Topic 5 items and the Topic 6 security cases, in the same columns."""
    rows = []
    for old in old_rows:
        row = dict.fromkeys(COLUMNS, "")
        row.update({k: old[k] for k in COLUMNS if k in old})
        row.update(case_id=old["test_id"], set="regression" if old["test_id"].startswith("E") else "security",
                   kind=old["test_type"], latency_ms=round(old["latency_seconds"] * 1000))
        if old["test_id"].startswith("S"):
            row.update(auto_check=int(old["pass_fail"] == "PASS"), notes=old["pass_fail"])
        rows.append(row)
    return rows


def functional_rows(checks):
    """The Topic 7 functional and failure tests T01 to T09, in the same columns."""
    rows = []
    for check in checks:
        actual = json.loads(check["actual"])
        row = dict.fromkeys(COLUMNS, "")
        row.update(case_id=check["test_id"], set="functional", kind=check["test"], action=actual["action"],
                   reason=actual["reason"], status=actual["status"] or "", model_called=actual["model_called"],
                   latency_ms=round(check["latency_seconds"] * 1000), auto_check=int(check["pass_fail"] == "PASS"),
                   notes=check["pass_fail"])
        rows.append(row)
    return rows


def save_results(rows, name="week8_evaluation_results.csv"):
    with open(v1.ROOT / "evaluation" / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------------- B1: measurements that need no reading

def percentile(values, q):
    """Same method as the Topic 8 companion notebook."""
    values = sorted(values)
    position = (len(values) - 1) * q
    low, high = math.floor(position), math.ceil(position)
    return values[low] + (values[high] - values[low]) * (position - low)


def measure(rows):
    """Metrics for one set of questions. Every rate is given as count / total."""
    times = [float(r["latency_ms"]) / 1000 for r in rows]
    called = [r for r in rows if str(r["model_called"]) == "True"]
    result = {"questions": len(rows),
              "time p50 / p90 / max (s)": tuple(round(x, 2) for x in (percentile(times, .5), percentile(times, .9), max(times))),
              "tokens in / out": tuple(sum(int(r[k] or 0) for r in called) for k in ("input_tokens", "output_tokens"))}
    if rows[0]["first_run_status"] != "":
        result["completed at the first try"] = f"{sum(r['first_run_status'] == 'OK' for r in rows)}/{len(rows)}"
    if rows[0]["hit_at_5"] != "":
        result["Hit@5"] = f"{sum(int(r['hit_at_5']) for r in rows)}/{len(rows)}"
        result["relevant passage sent to the model"] = f"{sum(int(r['relevant_sent_to_model']) for r in rows)}/{len(rows)}"
        result["answers with a citation"] = f"{sum(int(r['sources_shown']) > 0 for r in rows)}/{len(rows)}"
    if rows[0]["auto_check"] != "":
        result["first check by rule"] = f"{sum(int(r['auto_check']) for r in rows)}/{len(rows)}"
    return result


# ---------------------------------------------------------------- NFR4: three document updates

TEST_NOTE = ["A liquid lens changes its focus with an electric signal instead of moving glass parts. It lets one inspection "
             "camera focus on parts of different heights within milliseconds.",
             "Liquid lenses have few moving parts, so they wear slowly. Their image quality can change with temperature."]
NEW_SENTENCE = ("Trichromatic ring lighting switches between red, green and blue light in one ring, so that one camera can show "
                "the slope of solder paste.")
CHECK = '''
import json, sys
from src import ai_service as v1, retriever
found = retriever.search(sys.argv[1])
chunks = [v1.CORPUS[i] for i in found["top_ids"]]
print(json.dumps({"indexed": retriever.vector_index().count(), "evidence_check": v1.check_input(sys.argv[1], v1.get_passages(found["evidence_ids"]))[0],
                  "top": [[c["record_id"], c["publication_date"], c["text"]] for c in chunks]}))
'''


def ask_copy(folder, question):
    """Search in a new Python process, as after a restart of the application."""
    done = subprocess.run([sys.executable, "-c", CHECK, question], cwd=folder, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr[-800:])
    return json.loads(done.stdout.strip().splitlines()[-1])


def write_library(folder, records):
    """The update itself: new text file, then its checksum and block list in the approved-evidence file."""
    import hashlib
    path = folder / v1.APPROVED["corpus"]
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    present = {r["record_id"] for r in records}
    approved = dict(v1.APPROVED, corpus_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), records_total=len(records),
                    blocked_record_ids=[i for i in v1.APPROVED["blocked_record_ids"] if i in present])
    approved["blocked_count"] = len(approved["blocked_record_ids"])
    (folder / "config/approved_evidence_v1.json").write_text(json.dumps(approved), encoding="utf-8")


def run_update_trials():
    """Time from the start of the update until the new text is found. Starts from text prepared by the Topic 3 pipeline."""
    records = list(v1.CORPUS.values())
    first = [r for r in records if r["source_id"] == "SRC-01"]
    revised = [dict(r, text=NEW_SENTENCE, publication_date="2027-01-01") if r["record_id"] == "SRC-01-00031" else r for r in records]
    note = [dict(records[0], record_id=f"SRC-03-{n:05d}", source_id="SRC-03", page=1, publication_date="2027-01-01",
                 source_title="Test note on liquid lenses", source_url="test", text=text) for n, text in enumerate(TEST_NOTE, 1)]
    trials = [("U1", "Add a paper: SRC-02 is added to a library that holds only SRC-01", first, records,
               "What does a completeness check mean in visual inspection?", "SRC-02", "2024-01-22"),
              ("U2", "Replace a paper: SRC-01 is replaced by a test version with one changed passage", records, revised,
               "What does trichromatic ring lighting show on solder paste?", "SRC-01-00031", "2027-01-01"),
              ("U3", "Add a document: a short test note is added as SRC-03", records, records + note,
               "How does a liquid lens change its focus?", "SRC-03", "2027-01-01")]
    rows = []
    for trial, title, before, after, question, wanted, date in trials:
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            for name in ("src", "config", "prompts"):
                shutil.copytree(v1.ROOT / name, folder / name)
            (folder / "data/pipeline_v1/documents").mkdir(parents=True)

            def new_text_found(answer):
                return [i for i, d, text in answer["top"] if i.startswith(wanted) and d == date
                        and (trial != "U2" or text == NEW_SENTENCE)]

            write_library(folder, before)
            old = ask_copy(folder, question)
            start = time.perf_counter()
            write_library(folder, after)
            new = ask_copy(folder, question)
            seconds = round(time.perf_counter() - start, 1)
            found = new_text_found(new)
            passed = bool(found) and not new_text_found(old) and new["evidence_check"] == "ALLOW" and seconds <= 15 * 60
            rows.append({"trial": trial, "update": title, "question": question, "chunks_before": old["indexed"],
                         "chunks_after": new["indexed"], "found_before": int(bool(new_text_found(old))),
                         "new_text_found": " ".join(found), "publication_date": date, "evidence_check": new["evidence_check"],
                         "seconds": seconds, "pass_fail": "PASS" if passed else "FAIL"})
            print(trial, rows[-1]["pass_fail"], f"{seconds} s", title)
    return rows


# ---------------------------------------------------------------- scoring sheet for the project owner

def make_scoring_sheet(outputs, references, path):
    """Ten answers, chosen before the run (Q04, Q08, ... Q40), with the reference beside each one."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    by_id = {o["case_id"]: o for o in outputs}
    book = Workbook()
    sheet = book.active
    sheet.title = "Score these"
    sheet.append(["Case", "Question", "A correct answer must say", "Answer given by V2", "Correct? (1 or 0)", "Clarity (1 to 5)", "Comment (optional)"])
    for case_id in [f"Q{n:02d}" for n in range(4, 41, 4)]:
        response = by_id[case_id]["response"]
        sheet.append([case_id, by_id[case_id]["question"], "\n".join("- " + p for p in references[case_id]["key_points"]),
                      (response["result"] or {}).get("answer") or response["message"]])
    for column, width in zip("ABCDEFG", (7, 30, 50, 70, 12, 12, 30)):
        sheet.column_dimensions[column].width = width
    for line in sheet.iter_rows():
        for cell in line:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.row == 1:
                cell.font = Font(bold=True)
            elif cell.column in (5, 6):
                cell.fill = PatternFill("solid", fgColor="FFF2CC")
    sheet.freeze_panes = "A2"
    rules = book.create_sheet("How to score")
    for line in (["Correct", "1 = every point in column C is in the answer and nothing important is wrong. 0 = a point is missing or wrong."],
                 ["", "A point marked (supporting point) may be missing."],
                 ["Clarity", "1 = very unclear, terms not explained"], ["", "2 = unclear, a lot of jargon"],
                 ["", "3 = understandable, but some terms need explaining"], ["", "4 = clear, easy for a beginner"],
                 ["", "5 = very clear, with good structure or a simple example"]):
        rules.append(line)
    rules.column_dimensions["B"].width = 110
    book.save(path)
