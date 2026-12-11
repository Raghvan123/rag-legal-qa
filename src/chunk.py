"""Section-aware chunking for Indian Acts.

Each Act is split into sections first (so a chunk never mixes two sections),
then long sections are split into overlapping word windows.
Every chunk keeps: doc, section number, section title, and page range.
"""
import json
import re
from pathlib import Path

PROCESSED = Path("data/processed")

DOC_TITLES = {
    "consumer_protection_2019": "Consumer Protection Act, 2019",
    "it_act_2000": "Information Technology Act, 2000",
    "rti_2005": "Right to Information Act, 2005",
}

# A section starts a line like:  "39. Findings of District Commission.—(1) ..."
# Amendment markers may wrap it:   "1[66A. Punishment for ....—"
SECTION_RE = re.compile(
    r"(?:^|(?<=\]\s)|(?<=\.\s))(?:\d+\[)?(?P<num>\d{1,3}[A-Z]{0,2})\.\s+"
    r"(?P<title>(?:\d+\[)?[A-Z][^\n]{2,250}?)\.?\]?\s?[—–]{1,2}",
    re.MULTILINE,
)


FOOTNOTE_RE = re.compile(r"w\.e\.f|\bby Act\b|\bSubs\.|\bIns\.|omitted by|\bNotifn|\bvide\b", re.I)


def load_doc(doc_id):
    """Return the whole Act as one string plus a list of (char_offset, page)."""
    text, offsets = "", []
    for line in open(PROCESSED / f"{doc_id}.jsonl", encoding="utf-8"):
        r = json.loads(line)
        offsets.append((len(text), r["page"]))
        text += r["text"] + "\n"
    return text, offsets


def page_at(offsets, pos):
    page = offsets[0][1]
    for off, p in offsets:
        if off <= pos:
            page = p
        else:
            break
    return page


def split_sections(text):
    """Yield (num, title, start, end). Keeps only increasing section
    numbers so stray lines like '1. Subs. by Act...' (footnotes) are ignored."""
    found, last = [], 0
    # Skip front matter (index, amending-acts list) - the body starts at the enacting formula.
    body_start = text.find("BE it enacted")
    for m in SECTION_RE.finditer(text, body_start if body_start >= 0 else 0):
        n = int(re.match(r"\d+", m.group("num")).group())
        title = m.group("title")
        if n >= last and n <= last + 30 and not FOOTNOTE_RE.search(title):
            found.append((m.group("num"), title.strip(), m.start()))
            last = n
    out = []
    for i, (num, title, start) in enumerate(found):
        end = found[i + 1][2] if i + 1 < len(found) else len(text)
        out.append((num, title, start, end))
    return out


def window(words, size, overlap):
    if len(words) <= size:
        return [words]
    step = size - overlap
    return [words[i:i + size] for i in range(0, len(words) - overlap, step)]


def chunk_doc(doc_id, size=300, overlap=40):
    text, offsets = load_doc(doc_id)
    secs = split_sections(text)
    chunks = []
    # Text before the first section (preamble, index) is skipped on purpose.
    for num, title, start, end in secs:
        body = text[start:end].strip()
        words = body.split()
        for j, w in enumerate(window(words, size, overlap)):
            piece = " ".join(w)
            header = f"{DOC_TITLES[doc_id]} | Section {num}: {title}"
            chunks.append({
                "id": f"{doc_id}:s{num}:{j}",
                "doc": doc_id,
                "section": num,
                "title": title,
                "page": page_at(offsets, start),
                "text": piece,
                "embed_text": f"{header}\n{piece}",   # what gets embedded
            })
    return chunks


def chunk_all(size=300, overlap=40):
    allc = []
    for d in DOC_TITLES:
        allc += chunk_doc(d, size, overlap)
    return allc


if __name__ == "__main__":
    for d in DOC_TITLES:
        text, _ = load_doc(d)
        secs = split_sections(text)
        cs = chunk_doc(d)
        print(f"{d}: {len(secs)} sections -> {len(cs)} chunks; "
              f"first={secs[0][0]}, last={secs[-1][0]}")