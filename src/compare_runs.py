"""Compare two evaluation runs question by question.

    python src/compare_runs.py baseline baseline_rerank
Reads eval/results_<tag>.csv for each tag and lists the questions whose rank changed.
"""
import csv
import sys

a_tag, b_tag = sys.argv[1], sys.argv[2]


def load(tag):
    rows = list(csv.DictReader(open(f"eval/results_{tag}.csv", encoding="utf-8-sig")))
    return {r["id"]: r for r in rows if r["type"] != "unanswerable"}


def rank(r):
    return int(r["first_rank"]) if r["first_rank"] else 99


A, B = load(a_tag), load(b_tag)
better, worse = [], []
for qid in A:
    ra, rb = rank(A[qid]), rank(B[qid])
    if rb < ra:
        better.append((qid, ra, rb))
    elif rb > ra:
        worse.append((qid, ra, rb))


def fmt(x):
    return "not in top 10" if x == 99 else str(x)


print(f"{a_tag}  ->  {b_tag}   (rank of the first correct section)\n")
print(f"IMPROVED ({len(better)}):")
for q, ra, rb in sorted(better):
    print(f"  {q}: {fmt(ra)} -> {fmt(rb)}   {A[q]['gold']}")
print(f"\nWORSE ({len(worse)}):")
for q, ra, rb in sorted(worse):
    print(f"  {q}: {fmt(ra)} -> {fmt(rb)}   {A[q]['gold']}")
print(f"\nUNCHANGED: {len(A) - len(better) - len(worse)}")