"""Measure retrieval quality on eval/questions.csv (no LLM calls needed).

    python src/eval_retrieval.py                          # baseline index in data/index
    python src/eval_retrieval.py --index data/index_s150 --tag s150_bge
    python src/eval_retrieval.py --dedupe                 # count each section once per ranking

hit@k (any): at least one correct section is in the top k.
hit@k (all): every correct section is in the top k (matters for multi-part questions).
MRR: mean of 1/rank of the first correct section.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

from rag import Retriever
from rerank import DEFAULT_MODEL, RerankRetriever

QUESTIONS = Path("eval/questions.csv")


def gold_of(r):
    acts = [a.strip() for a in r["act"].split(";")]
    secs = [s.strip().upper() for s in r["section"].split(";")]
    return list(zip(acts, secs))


def ranked_sections(hits, dedupe):
    seq = [(h["doc"], h["section"].upper()) for h in hits]
    if dedupe:
        seen, out = set(), []
        for x in seq:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    return seq


def evaluate(retriever, rows, ks=(1, 3, 5, 10), dedupe=False):
    kmax = max(ks)
    details = []
    for r in rows:
        hits = retriever.retrieve(r["question"], kmax * 4 if dedupe else kmax)
        if r["type"] == "unanswerable":
            details.append({"id": r["id"], "type": "unanswerable", "act": "none",
                            "gold": "", "first_rank": "", "all_rank": "",
                            "top_score": round(hits[0]["score"], 3), "top3": ""})
            continue
        ranked = ranked_sections(hits, dedupe)[:kmax]
        gold = gold_of(r)
        ranks = [ranked.index(g) + 1 if g in ranked else None for g in gold]
        found = [x for x in ranks if x]
        details.append({
            "id": r["id"], "type": r["type"], "act": gold[0][0],
            "gold": ";".join(f"{a}:{s}" for a, s in gold),
            "first_rank": min(found) if found else "",
            "all_rank": max(found) if len(found) == len(gold) else "",
            "top_score": round(hits[0]["score"], 3),
            "top3": " | ".join(f"{d}:{s}" for d, s in ranked[:3]),
        })
    return details


def summarise(details, ks=(1, 3, 5, 10)):
    ans = [d for d in details if d["type"] != "unanswerable"]

    def stats(group):
        n = len(group)
        if n == 0:
            return None
        s = {"n": n}
        for k in ks:
            s[f"any@{k}"] = sum(1 for d in group if d["first_rank"] != "" and d["first_rank"] <= k) / n
            s[f"all@{k}"] = sum(1 for d in group if d["all_rank"] != "" and d["all_rank"] <= k) / n
        s["mrr"] = sum(1 / d["first_rank"] for d in group if d["first_rank"] != "") / n
        return s

    out = {"overall": stats(ans)}
    for t in ("simple", "multi"):
        out[t] = stats([d for d in ans if d["type"] == t])
    for a in ("consumer_protection_2019", "it_act_2000", "rti_2005"):
        out[a] = stats([d for d in ans if d["act"] == a])
    return out


def print_summary(summary, ks=(1, 3, 5, 10)):
    head = f"{'group':26s}{'n':>4s} " + " ".join(f"any@{k:<2d}" for k in ks) + "  all@5   MRR"
    print(head)
    for name, s in summary.items():
        if not s:
            continue
        print(f"{name:26s}{s['n']:4d} " + " ".join(f"{s[f'any@{k}']:6.2f}" for k in ks)
              + f"  {s['all@5']:5.2f}  {s['mrr']:5.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="data/index")
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--dedupe", action="store_true")
    ap.add_argument("--rerank", action="store_true", help="re-order candidates with a cross-encoder")
    ap.add_argument("--candidates", type=int, default=20, help="how many candidates to re-rank")
    ap.add_argument("--reranker", default=DEFAULT_MODEL)
    a = ap.parse_args()

    rows = list(csv.DictReader(open(QUESTIONS, encoding="utf-8-sig")))
    r = Retriever(a.index)
    if a.rerank:
        r = RerankRetriever(r, a.reranker, a.candidates)
    details = evaluate(r, rows, dedupe=a.dedupe)
    summary = summarise(details)

    print(f"\nindex={a.index}  model={r.model_name}  dedupe={a.dedupe}  "
          f"({sum(1 for d in details if d['type'] != 'unanswerable')} answerable questions)\n")
    print_summary(summary)

    misses = [d for d in details if d["type"] != "unanswerable" and d["first_rank"] == ""]
    print(f"\nMissed completely in top 10 ({len(misses)}):")
    for d in misses:
        print(f"  {d['id']}  wanted {d['gold']}   got {d['top3']}")

    Path("eval").mkdir(exist_ok=True)
    with open(f"eval/results_{a.tag}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0].keys()))
        w.writeheader()
        w.writerows(details)
    # one-line summary appended for comparing runs later
    s = summary["overall"]
    new = not Path("eval/summary.csv").exists()
    with open("eval/summary.csv", "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["tag", "index", "model", "dedupe", "n", "any@1", "any@3", "any@5",
                        "any@10", "all@5", "mrr"])
        w.writerow([a.tag, a.index, r.model_name, a.dedupe, s["n"]]
                   + [round(s[k], 3) for k in ("any@1", "any@3", "any@5", "any@10", "all@5", "mrr")])
    print(f"\nSaved eval/results_{a.tag}.csv and appended eval/summary.csv")