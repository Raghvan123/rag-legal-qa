"""Run all 40 questions through search + LLM and save the answers for scoring.

    python src/run_e2e.py --rerank --tag final            # re-ranked search, k = 5
    python src/run_e2e.py --index data/index --k 8 --tag k8

Needs the LLM environment variables (LLM_PROVIDER, LLM_URL, LLM_API_KEY, LLM_MODEL).
Answers are cached on disk, so re-running costs no extra API calls.
Output: eval/e2e_<tag>.csv  -> then fill the blank 'score' cells and run e2e_score.py
"""
import argparse
import csv
import re
import time
from pathlib import Path

from rag import NOT_FOUND, Retriever, answer
from rerank import DEFAULT_MODEL, RerankRetriever


def gold_of(r):
    return list(zip([a.strip() for a in r["act"].split(";")],
                    [s.strip().upper() for s in r["section"].split(";")]))


def cites_gold(text, gold):
    """Heuristic: does the answer mention every correct section number?"""
    return all(re.search(rf"(?i)\bsection\s*{re.escape(s)}\b|\bs\.\s*{re.escape(s)}\b", text) for _, s in gold)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="data/index")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--rerank", action="store_true")
    ap.add_argument("--candidates", type=int, default=20)
    ap.add_argument("--reranker", default=DEFAULT_MODEL)
    ap.add_argument("--tag", default="final")
    ap.add_argument("--sleep", type=float, default=1.0)
    ap.add_argument("--types", nargs="*", default=None, help="only these question types, e.g. multi")
    a = ap.parse_args()

    rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8-sig")))
    if a.types:
        rows = [r for r in rows if r["type"] in a.types]
    retr = Retriever(a.index)
    if a.rerank:
        retr = RerankRetriever(retr, a.reranker, a.candidates)

    out = []
    for i, r in enumerate(rows, 1):
        text, hits = "", []
        for attempt in range(1, 4):
            try:
                text, hits = answer(r["question"], retr, a.k)
                break
            except Exception as e:                       # rate limit etc.
                text = f"ERROR: {e}"
                print(f"  {r['id']} attempt {attempt} failed: {str(e)[:80]}")
                time.sleep(20 * attempt)
        refused = NOT_FOUND.lower() in text.lower()
        unans = r["type"] == "unanswerable"
        gold = [] if unans else gold_of(r)
        retrieved = {(h["doc"], h["section"].upper()) for h in hits}
        if text.startswith("ERROR"):
            score = "error"
        elif unans:
            score = "correct_refusal" if refused else ""          # blank = check by hand
        else:
            score = "refused" if refused else ""                  # blank = score by hand
        out.append({
            "id": r["id"], "type": r["type"], "question": r["question"],
            "reference_answer": r["answer"], "system_answer": text.strip(),
            "gold_sections": ";".join(f"{d}:{s}" for d, s in gold),
            "all_gold_retrieved": "" if unans else all(g in retrieved for g in gold),
            "cites_gold_section": "" if (unans or refused) else cites_gold(text, gold),
            "score": score, "comment": "",
        })
        print(f"[{i}/{len(rows)}] {r['id']} {r['type']:12s} refused={refused}")
        time.sleep(a.sleep)

    path = Path(f"eval/e2e_{a.tag}.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    blank = sum(1 for o in out if o["score"] == "")
    print(f"\nSaved {path}. {blank} row(s) still need a score from you.")