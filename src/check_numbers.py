"""Second safety net for the question file: every number in an answer must appear
in the text of the section(s) the question points to.

    python src/check_numbers.py

It cannot judge meaning, only catch wrong numbers (e.g. '60 days' when the Act says 'thirty').
"""
import csv
import re

from chunk import load_doc, split_sections

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
        "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}


def words(n):
    if n < 20:
        return {ONES[n]}
    t, u = divmod(n, 10)
    return {TENS[t * 10]} if u == 0 else {f"{TENS[t * 10]}-{ONES[u]}", f"{TENS[t * 10]} {ONES[u]}"}


def forms(n):
    """Ways the number n may be written in an Act."""
    out = {str(n), f"{n:,}"}
    if n < 100:
        out |= words(n)
    if 100 <= n < 1000:
        base = f"{ONES[n // 100]} hundred"
        out.add(base) if n % 100 == 0 else out.update(f"{base} and {w}" for w in words(n % 100))
    if n % 1000 == 0 and n < 100000:
        out |= {w + " thousand" for w in words(n // 1000)} if n // 1000 < 100 else set()
    return out


WORD2NUM = {w: i for i in range(20) for w in [ONES[i]]}
WORD2NUM.update({v: k for k, v in TENS.items()})
WORD_RE = re.compile(r"\b(" + "|".join(sorted(WORD2NUM, key=len, reverse=True)) + r")\b", re.I)

cache = {}


def sec_text(doc, num):
    if doc not in cache:
        text, _ = load_doc(doc)
        cache[doc] = (text, split_sections(text))
    text, secs = cache[doc]
    for n, t, a, b in secs:
        if n.upper() == num.upper():
            return text[a:b].lower()
    return ""


def numbers_in(answer):
    nums = set()
    for m in re.finditer(r"\d[\d,]*", answer):
        s = m.group().rstrip(",").replace(",", "")
        if s:
            nums.add(int(s))
    for m in WORD_RE.finditer(answer):
        nums.add(WORD2NUM[m.group().lower()])
    return {n for n in nums if n > 0}


bad = 0
rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8-sig")))
for r in rows:
    if r["type"] == "unanswerable":
        continue
    text = " ".join(sec_text(a.strip(), s.strip())
                    for a, s in zip(r["act"].split(";"), r["section"].split(";")))
    # remove the 'section 14(3)'-style references from the answer before checking
    ans = re.sub(r"(?i)\b(sub-)?sections?\s*\(?\d+[A-Z]?\)?(\(\w+\))*", "", r["answer"])
    ans = re.sub(r"\(\w{1,3}\)", "", ans)
    missing = [n for n in sorted(numbers_in(ans)) if not any(f in text for f in forms(n))]
    if missing:
        bad += 1
        print(f"{r['id']}: number(s) {missing} in the answer not found in {r['act']} s.{r['section']}")
        print(f"      answer: {r['answer'][:150]}")
print(f"\nChecked {sum(1 for r in rows if r['type'] != 'unanswerable')} answers; {bad} with unmatched numbers.")