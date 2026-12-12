"""Helper for writing evaluation questions.

  python src/lookup.py show it_act_2000 43A      -> full text, title and start page of a section
  python src/lookup.py find "intermediary"       -> every section that mentions a word
  python src/lookup.py list it_act_2000          -> all sections of an Act (number, title, page)
"""
import re
import sys

from chunk import DOC_TITLES, load_doc, page_at, split_sections


def sections(doc):
    text, offsets = load_doc(doc)
    return text, offsets, split_sections(text)


def show(doc, num):
    text, offsets, secs = sections(doc)
    for n, title, a, b in secs:
        if n.upper() == num.upper():
            print(f"{DOC_TITLES[doc]} | Section {n}: {title} | starts on page {page_at(offsets, a)}\n")
            print(text[a:b].strip())
            return
    print(f"Section {num} not found in {doc} (it may be an omitted section).")


def find(word):
    for doc in DOC_TITLES:
        text, offsets, secs = sections(doc)
        for n, title, a, b in secs:
            body = text[a:b]
            hits = len(re.findall(re.escape(word), body, re.I))
            if hits:
                print(f"{doc:26s} s.{n:5s} p.{page_at(offsets, a):<3d} {hits:2d}x  {title[:60]}")


def list_all(doc):
    text, offsets, secs = sections(doc)
    for n, title, a, b in secs:
        print(f"s.{n:5s} p.{page_at(offsets, a):<3d} {title[:70]}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "show" and len(sys.argv) == 4:
        show(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "find":
        find(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "list":
        list_all(sys.argv[2])
    else:
        print(__doc__)