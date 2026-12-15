"""Show what the search actually returned for the questions it got wrong.

    python src/show_failures.py --worst 6                     # 6 worst-ranked questions
    python src/show_failures.py --ids Q25 Q03 Q20             # specific questions
    python src/show_failures.py --index data/index_s150_minilm --worst 6

For each question: the correct section(s), then the top 5 retrieved chunks with a star
on the correct ones, and the opening of the correct section if it was not in the top 5.
"""
import argparse
import csv

from chunk import DOC_TITLES, load_doc, split_sections
from rag import Retriever


def gold_of(r):
    return list(zip([a.strip() for a in r["act"].split(";")],
                    [s.strip().upper() for s in r["section"].split(";")]))


def opening(doc, num, n=350):
    text, _ = load_doc(doc)
    for sn, title, a, b in split_sections(text):
        if sn.upper() == num:
            return text[a:b].strip()[:n].replace("\n", " ")
    return "(section text not found)"


def first_rank(hits, gold):
    ranks = [i + 1 for i, h in enumerate(hits) if (h["doc"], h["section"].upper()) in gold]
    return min(ranks) if ranks else 99


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="data/index")
    ap.add_argument("--worst", type=int, default=0)
    ap.add_argument("--ids", nargs="*", default=[])
    a = ap.parse_args()

    rows = [r for r in csv.DictReader(open("eval/questions.csv", encoding="utf-8-sig"))
            if r["type"] != "unanswerable"]
    ret = Retriever(a.index)
    if a.ids:
        chosen = [r for r in rows if r["id"] in a.ids]
    else:
        scored = [(first_rank(ret.retrieve(r["question"], 10), set(gold_of(r))), r["id"], r) for r in rows]
        scored.sort(key=lambda x: (-x[0], x[1]))
        chosen = [r for _, _, r in scored[:a.worst or 6]]

    for r in chosen:
        gold = gold_of(r)
        hits = ret.retrieve(r["question"], 5)
        print("=" * 95)
        print(f"{r['id']} ({r['type']})  {r['question']}")
        print("CORRECT:", ", ".join(f"{d} s.{s}" for d, s in gold))
        for i, h in enumerate(hits, 1):
            star = "*" if (h["doc"], h["section"].upper()) in gold else " "
            print(f" {star}{i}. {h['score']:.3f} {h['doc']} s.{h['section']} {h['title'][:55]}")
            print("      " + h["text"][:230].replace("\n", " "))
        for d, s in gold:
            if not any((h["doc"], h["section"].upper()) == (d, s) for h in hits):
                print(f"   NOT IN TOP 5 -> correct section {d} s.{s} begins:")
                print("      " + opening(d, s))