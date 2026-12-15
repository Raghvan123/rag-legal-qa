"""Review the drafted questions one by one against the Act text.

    python src/verify.py            # review every row whose notes still say DRAFT
    python src/verify.py Q10 Q11    # review only these ids

For each question you see the question, the drafted answer and the full text of the
section(s) it points to. Then type:
    y  = answer matches the text  -> notes get "verified"
    e  = edit the answer (you type the corrected one), then it is marked verified
    s  = skip for now
    f  = show the full section text (it is shortened by default)
    q  = save and quit
Always compare numbers (days, rupees, years) with the PDF page printed in the header.
"""
import csv
import sys
from pathlib import Path

from chunk import DOC_TITLES, load_doc, page_at, split_sections

CSV = Path("eval/questions.csv")
SHOW = 2200

cache = {}


def section_text(doc, num):
    if doc not in cache:
        text, offsets = load_doc(doc)
        cache[doc] = (text, offsets, split_sections(text))
    text, offsets, secs = cache[doc]
    for n, title, a, b in secs:
        if n.upper() == num.upper():
            return f"{DOC_TITLES[doc]} | Section {n}: {title} | starts PDF page {page_at(offsets, a)}", text[a:b].strip()
    return f"{doc} section {num} NOT FOUND", ""


def save(rows, fields):
    try:
        with open(CSV, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    except PermissionError:
        sys.exit("Cannot write eval/questions.csv - close it in Excel (or any other program) and run again.")


def main(ids):
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    fields = list(rows[0].keys())
    todo = [r for r in rows if (r["id"] in ids if ids else "DRAFT" in r["notes"])]
    print(f"{len(todo)} question(s) to review.\n")
    for i, r in enumerate(todo, 1):
        print("=" * 90)
        print(f"[{i}/{len(todo)}] {r['id']}  ({r['type']})")
        print("QUESTION:", r["question"])
        print("DRAFT ANSWER:", r["answer"])
        if r["type"] == "unanswerable":
            print("\nThis one should NOT be answerable from the three Acts. Run:")
            print('   python src\\lookup.py find "<key word>"   and confirm nothing relevant appears.')
        else:
            pairs = list(zip(r["act"].split(";"), r["section"].split(";")))
            secs = [section_text(a.strip(), s.strip()) for a, s in pairs]
            for head, body in secs:
                print("\n--- " + head)
                print(body[:SHOW] + ("\n[... shortened - type f for full text]" if len(body) > SHOW else ""))
        while True:
            c = input("\n[y]es / [e]dit / [s]kip / [f]ull / [q]uit > ").strip().lower()
            if c == "f" and r["type"] != "unanswerable":
                for head, body in secs:
                    print("\n--- " + head + "\n" + body)
                continue
            break
        if c == "q":
            break
        if c == "e":
            new = input("Type the corrected answer: ").strip()
            if new:
                r["answer"] = new
            c = "y"
        if c == "y":
            r["notes"] = r["notes"].replace("DRAFT - verify against PDF", "verified")
            if "verified" not in r["notes"]:
                r["notes"] = (r["notes"] + "; verified").strip("; ")
        save(rows, fields)          # saved after every question
    save(rows, fields)
    left = sum(1 for r in rows if "DRAFT" in r["notes"])
    print(f"\nSaved. Still marked DRAFT: {left}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))