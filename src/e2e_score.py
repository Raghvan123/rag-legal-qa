"""Summarise the hand-scored end-to-end results.

    python src/e2e_score.py final
Allowed scores in the 'score' column:
  answerable:    correct | partial | wrong | refused
  unanswerable:  correct_refusal | invented
(Leave 'comment' for notes.)
"""
import csv
import sys
from collections import Counter

tag = sys.argv[1] if len(sys.argv) > 1 else "final"
rows = list(csv.DictReader(open(f"eval/e2e_{tag}.csv", encoding="utf-8-sig")))
ALLOWED = {"correct", "partial", "wrong", "refused", "correct_refusal", "invented", "error"}

blank = [r["id"] for r in rows if r["score"] == ""]
bad = [(r["id"], r["score"]) for r in rows if r["score"] not in ALLOWED and r["score"] != ""]
if blank:
    print("STILL BLANK:", ", ".join(blank))
if bad:
    print("UNKNOWN SCORE VALUES:", bad)

ans = [r for r in rows if r["type"] != "unanswerable"]
una = [r for r in rows if r["type"] == "unanswerable"]


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"


print(f"\nAnswerable questions ({len(ans)}):")
c = Counter(r["score"] for r in ans)
for k in ("correct", "partial", "wrong", "refused", "error", ""):
    if c.get(k):
        print(f"  {k or 'blank':9s} {pct(c[k], len(ans))}")
print("  by type:")
for t in ("simple", "multi"):
    g = [r for r in ans if r["type"] == t]
    cc = Counter(r["score"] for r in g)
    print(f"    {t:7s} n={len(g)}  correct {pct(cc['correct'], len(g))}  partial {cc['partial']}  wrong {cc['wrong']}  refused {cc['refused']}")

given = [r for r in ans if r["score"] in ("correct", "partial", "wrong")]
cites = [r for r in given if r["cites_gold_section"] == "True"]
print(f"\nAnswers that cite every correct section (heuristic): {pct(len(cites), len(given))}")
ret = [r for r in ans if r["all_gold_retrieved"] == "True"]
print(f"Questions where all correct sections were retrieved: {pct(len(ret), len(ans))}")
wrong_with_gold = [r["id"] for r in ans if r["score"] in ("wrong", "partial", "refused") and r["all_gold_retrieved"] == "True"]
print(f"Wrong/partial/refused although the right sections WERE retrieved (LLM problem): {wrong_with_gold}")
wrong_no_gold = [r["id"] for r in ans if r["score"] in ("wrong", "partial", "refused") and r["all_gold_retrieved"] != "True"]
print(f"Wrong/partial/refused because retrieval missed a section (retrieval problem):    {wrong_no_gold}")

print(f"\nUnanswerable questions ({len(una)}):")
cu = Counter(r["score"] for r in una)
print(f"  refused correctly {pct(cu['correct_refusal'], len(una))}   invented an answer {pct(cu['invented'], len(una))}")