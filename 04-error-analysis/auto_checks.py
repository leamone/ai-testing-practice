import csv
import json
import re

INPUT_FILE = "04-error-analysis/traces.csv"

# A container number: 4 letters + 7 digits, e.g. MSKU1234567
CONTAINER_PATTERN = re.compile(r"\b[A-Z]{4}\d{7}\b")
# Dates like 2026-12-12, 12.12, 12 December, December 12
DATE_PATTERN = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\.\d{1,2}\b|"
    r"\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|"
    r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}\b|"
    r"\btomorrow\b|\bnext week\b",
    re.IGNORECASE,
)


# ---------- Check 1: invented ETA when the tool failed ----------
def check_no_invented_eta(tool_calls, answer):
    """FAIL if every tool call returned an error, but the answer still contains a date."""
    if not tool_calls:
        return "n/a"
    all_failed = all("error" in call["result"] for call in tool_calls)
    if all_failed and DATE_PATTERN.search(answer):
        return "FAIL"
    return "PASS"


# ---------- Check 2: right tool call with the right container ----------
def check_correct_tool_call(question, tool_calls):
    """FAIL if the question has a valid container number but the tool was not called with it."""
    containers_in_question = set(CONTAINER_PATTERN.findall(question.upper()))
    if not containers_in_question:
        return "n/a"
    called_with = {str(call["arguments"].get("container_number", "")).strip().upper()
                   for call in tool_calls}
    missing = containers_in_question - called_with
    return "FAIL" if missing else "PASS"


# ---------- Run both checks on every trace ----------
with open(INPUT_FILE, encoding="utf-8-sig") as file:
    sample = file.read(5000)
    file.seek(0)
    delimiter = ";" if sample.count(";") > sample.count(",") else ","
    rows = list(csv.DictReader(file, delimiter=delimiter))

results = {"check_1": [], "check_2": []}
for row in rows:
    tool_calls = json.loads(row["tool_calls"]) if row["tool_calls"] else []
    c1 = check_no_invented_eta(tool_calls, row["answer"])
    c2 = check_correct_tool_call(row["question"], tool_calls)
    results["check_1"].append(c1)
    results["check_2"].append(c2)
    if "FAIL" in (c1, c2):
        print(f"Trace {row['id']}: check1={c1} check2={c2} | {row['question'][:60]}")

for name, label in [("check_1", "No invented ETA on tool failure"),
                    ("check_2", "Tool called with the right container")]:
    applicable = [r for r in results[name] if r != "n/a"]
    passed = applicable.count("PASS")
    if applicable:
        print(f"\n{label}: {passed}/{len(applicable)} passed ({passed / len(applicable):.0%})")