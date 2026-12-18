"""Score the end-to-end answers one by one in the terminal.

    python src/score_e2e.py final            # review every row whose score is blank
    python src/score_e2e.py final Q30 Q02    # review only these ids (even if already scored)

Keys:  c = correct   p = partial   w = wrong   s = skip   q = save and quit
(for an unanswerable question that got an answer:  i = invented, o = actually fine)
Compare the key facts (numbers, who, what) of SYSTEM ANSWER with REFERENCE ANSWER.
After p or w you may type a short comment (Enter to skip).
"""
import csv
import sys
from pathlib import Path

tag = sys.argv[1] if len(sys.argv) > 1 else "final"
ids = set(sys.argv[2:])
path = Path(f"eval/e2e_{tag}.csv")
rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
fields = list(rows[0].keys())


def save():
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    except PermissionError:
        sys.exit(f"Cannot write {path} - close it in Excel and run again.")


todo = [r for r in rows if (r["id"] in ids if ids else r["score"] == "")]
print(f"{len(todo)} row(s) to score.\n")
for i, r in enumerate(todo, 1):
    una = r["type"] == "unanswerable"
    print("=" * 90)
    print(f"[{i}/{len(todo)}] {r['id']} ({r['type']})   all correct sections retrieved: "
          f"{r['all_gold_retrieved'] or 'n/a'}   cites them: {r['cites_gold_section'] or 'n/a'}")
    print("QUESTION:        ", r["question"])
    print("REFERENCE ANSWER:", r["reference_answer"])
    print("SYSTEM ANSWER:   ", r["system_answer"])
    if r["gold_sections"]:
        print("CORRECT SECTIONS:", r["gold_sections"])
    keys = "[i]nvented / [o]k / [s]kip / [q]uit" if una else "[c]orrect / [p]artial / [w]rong / [s]kip / [q]uit"
    while True:
        k = input(f"\n{keys} > ").strip().lower()
        if k in ("q", "s") or k in (("i", "o") if una else ("c", "p", "w")):
            break
    if k == "q":
        break
    if k == "s":
        continue
    r["score"] = {"c": "correct", "p": "partial", "w": "wrong", "i": "invented", "o": "correct_refusal"}[k]
    if k in ("p", "w", "i"):
        r["comment"] = input("comment (Enter to skip) > ").strip()
    save()
save()
print("\nSaved. Blank rows left:", sum(1 for r in rows if r["score"] == ""))