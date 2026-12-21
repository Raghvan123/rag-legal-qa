"""Build the results tables for the report from your own result files.

    python src/make_report_tables.py [e2e_tag]      # default tag: final
Reads eval/summary.csv and eval/e2e_<tag>.csv, writes eval/report_tables.md.
Copy the tables from that file into the report so no number is typed by hand.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

tag = sys.argv[1] if len(sys.argv) > 1 else "final"
out = []

# ---- Table 1: retrieval experiments
rows = list(csv.DictReader(open("eval/summary.csv", encoding="utf-8-sig")))
rows = [r for r in rows if r["dedupe"].upper() == "FALSE"]
rows.sort(key=lambda r: -float(r["mrr"]))
out.append("## Table 1. Retrieval results on the 35 answerable questions\n")
out.append("| Run (tag) | Model | any@1 | any@3 | any@5 | any@10 | all@5 | MRR |")
out.append("|---|---|---|---|---|---|---|---|")
for r in rows:
    m = r["model"]
    model = (m.split("+rerank")[0].split("/")[-1] + " + re-ranker") if "+rerank" in m else m.split("/")[-1]
    out.append(f"| {r['tag']} | {model} | " + " | ".join(f"{float(r[k]):.3f}" for k in
               ("any@1", "any@3", "any@5", "any@10", "all@5", "mrr")) + " |")
out.append("\nany@k: a correct section is among the top k. all@5: every needed section is in the top 5. "
           "MRR: mean reciprocal rank of the first correct section. One question is about 0.029.\n")

# ---- Table 2: end-to-end
e2e = list(csv.DictReader(open(f"eval/e2e_{tag}.csv", encoding="utf-8-sig")))
ans = [r for r in e2e if r["type"] != "unanswerable"]
una = [r for r in e2e if r["type"] == "unanswerable"]
out.append(f"## Table 2. End-to-end answer quality (run '{tag}')\n")
out.append("| Group | n | correct | partial | wrong | refused |")
out.append("|---|---|---|---|---|---|")
for name, grp in (("simple", [r for r in ans if r["type"] == "simple"]),
                  ("multi-part", [r for r in ans if r["type"] == "multi"]), ("all answerable", ans)):
    c = Counter(r["score"] for r in grp)
    out.append(f"| {name} | {len(grp)} | {c['correct']} | {c['partial']} | {c['wrong']} | {c['refused']} |")
cu = Counter(r["score"] for r in una)
out.append(f"\nUnanswerable questions: {len(una)}; refused correctly {cu['correct_refusal']}, "
           f"invented an answer {cu['invented']}.\n")

# ---- Table 3: retrieval completeness vs correctness
out.append("## Table 3. Did search supply every needed section?\n")
out.append("| All needed sections retrieved | questions | answered correctly |")
out.append("|---|---|---|")
for flag, label in (("True", "yes"), ("False", "no")):
    g = [r for r in ans if r["all_gold_retrieved"] == flag]
    out.append(f"| {label} | {len(g)} | {sum(1 for r in g if r['score'] == 'correct')} |")

# ---- Table 4: every answer that was not fully correct
out.append("\n## Table 4. Answers that were not fully correct\n")
out.append("| Id | Type | Score | All sections retrieved | Scorer's comment |")
out.append("|---|---|---|---|---|")
for r in e2e:
    if r["score"] not in ("correct", "correct_refusal"):
        out.append(f"| {r['id']} | {r['type']} | {r['score']} | {r['all_gold_retrieved'] or 'n/a'} | {r['comment'] or '(no comment)'} |")

Path("eval/report_tables.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
print("\nSaved eval/report_tables.md")