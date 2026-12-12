"""Check eval/questions.csv for mistakes before you use it for experiments.

    python src/validate_questions.py

For multi-section questions, put several values separated by ';' in act, section
and page (same number of entries in each), e.g.  rti_2005;rti_2005 | 7;19 | 9;17
"""
import csv
import sys
from collections import Counter
from pathlib import Path

from chunk import DOC_TITLES, load_doc, page_at, split_sections

CSV = Path("eval/questions.csv")
COLS = ["id", "question", "type", "answer", "act", "section", "page", "notes"]
TYPES = {"simple", "multi", "unanswerable"}

# Section -> start page, built the same way as the chunks
truth = {}
for d in DOC_TITLES:
    text, offsets = load_doc(d)
    truth[d] = {n.upper(): page_at(offsets, a) for n, t, a, b in split_sections(text)}

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
errors, warns = [], []

if not rows:
    sys.exit("No rows found in eval/questions.csv")
missing = [c for c in COLS if c not in rows[0]]
if missing:
    sys.exit(f"Missing columns: {missing}")

ids = Counter(r["id"] for r in rows)
for r in rows:
    q = r["id"]
    if ids[q] > 1:
        errors.append(f"{q}: duplicate id")
    if r["type"] not in TYPES:
        errors.append(f"{q}: type must be one of {sorted(TYPES)} (got '{r['type']}')")
    if not r["question"].strip().endswith("?"):
        warns.append(f"{q}: question does not end with '?'")
    if not r["answer"].strip():
        errors.append(f"{q}: empty answer")
    if r["type"] == "unanswerable":
        continue
    acts = [x.strip() for x in r["act"].split(";")]
    secs = [x.strip() for x in r["section"].split(";")]
    pages = [x.strip() for x in r["page"].split(";")]
    if not (len(acts) == len(secs) == len(pages)):
        errors.append(f"{q}: act/section/page must have the same number of ';' entries")
        continue
    if r["type"] == "multi" and len(secs) < 2:
        warns.append(f"{q}: type is 'multi' but only one section is listed")
    for a, s, p in zip(acts, secs, pages):
        if a not in DOC_TITLES:
            errors.append(f"{q}: unknown act '{a}' (use {list(DOC_TITLES)})")
        elif s.upper() not in truth[a]:
            errors.append(f"{q}: section {s} not found in {a} (omitted or mistyped?)")
        elif str(truth[a][s.upper()]) != p:
            errors.append(f"{q}: {a} s.{s} starts on page {truth[a][s.upper()]}, you wrote {p}")

print(f"{len(rows)} questions")
print("by type:", dict(Counter(r["type"] for r in rows)),
      "  (targets: simple 25, multi 10, unanswerable 5)")
acts = Counter(a.strip() for r in rows if r["type"] != "unanswerable" for a in r["act"].split(";"))
print("by act :", dict(acts), "  (targets: ~14 consumer, ~12 IT, ~9 RTI)")
for w in warns:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("\nOK - no errors" if not errors else f"\n{len(errors)} error(s) to fix")